import asyncio
import os
import duckdb
import pandas as pd
from dotenv import load_dotenv # comment when deploying

class DataLoader:
    def __init__(self):
        load_dotenv() # comment when deploying
        # This is the file path to the data
        # self.path: str = 'data/WHR2024.csv'
        self.path: str = "data/encrypted_data.duckdb"
        # Ensure we load at least the columns we need for the app
        self.COLUMNS = [
            "Year",
            "Country name",
            "Ladder score",
            "Explained by: Log GDP per capita",
        ]
        self.happiness_data: pd.DataFrame | None = None
        self.country_list: dict[str, str] = []
        self.dict_years: dict = {}

    def _require_data(self):
        if self.happiness_data is None:
            raise ValueError("Data not loaded. Please call load_data() first.")

    def _connect_duckdb(self, is_encrypted: bool) -> duckdb.DuckDBPyConnection:
        con = None
        try:
            con = duckdb.connect()
            if is_encrypted:
                con.execute("""
                    INSTALL httpfs;
                    LOAD httpfs;
                """)
            return con
        except Exception:
            if con is not None:
                con.close()
            raise

    async def load_data(self) -> pd.DataFrame:
        # CSV file
        # self.happiness_data = await asyncio.to_thread(
        #     pd.read_csv,
        #     self.path,
        #     usecols=self.COLUMNS,
        # )
        # DuckDB file
        self.happiness_data = await self.get_data_duckdb(
            'SELECT Year, "Country name", "Ladder score", "Explained by: Log GDP per capita" FROM whr2024',
            is_encrypted=True,
        )

        self.country_list = self.happiness_data["Country name"].unique().tolist()
        self.dict_years = {str(year): str(year) for year in sorted(self.happiness_data['Year'].unique())}
        return self.happiness_data

    # It runs duckdb calls on a thread
    async def get_data_duckdb(self, query: str, is_encrypted: bool = True) -> pd.DataFrame:
        def _run_query():
            con = None
            try:
                con = self._connect_duckdb(is_encrypted)
                if is_encrypted:
                    con.execute(f"""
                        ATTACH '{self.path}' AS enc (
                            READ_ONLY,
                            ENCRYPTION_KEY '{str(os.getenv("DUCKDB_KEY"))}',
                            ENCRYPTION_CIPHER 'GCM'
                        );
                    """)
                else:
                    con.execute(f"""
                        ATTACH '{self.path}' AS enc (READ_ONLY);
                    """)
                con.execute("USE enc;")
                return con.execute(query).fetchdf()

            except Exception as e:
                print(f"DuckDB error: {e}")
                raise

            finally:
                if con is not None:
                    con.close()

        return await asyncio.to_thread(_run_query)

    async def save_form_data(self, df: pd.DataFrame) -> None:
        def _run_query():
            con = None
            try:
                con = self._connect_duckdb(is_encrypted=True)
                con.execute(f"""
                    ATTACH '{self.path}' AS enc (
                        ENCRYPTION_KEY '{str(os.getenv("DUCKDB_KEY"))}',
                        ENCRYPTION_CIPHER 'GCM'
                    );
                    USE enc;
                """)
                con.register("form_submission", df)
                con.execute("""
                    INSERT INTO whr2024_form (
                        name,
                        email,
                        country,
                        age,
                        efficiency,
                        accessibility,
                        theme
                    )
                    SELECT
                        name,
                        email,
                        country,
                        age,
                        efficiency,
                        accessibility,
                        theme
                    FROM form_submission;
                """)

            except Exception as e:
                print(f"DuckDB error: {e}")
                raise

            finally:
                if con is not None:
                    con.close()

        await asyncio.to_thread(_run_query)

    async def get_top_happiest_countries(self, year: int, top: int) -> pd.DataFrame:
        self._require_data()
        data = self.happiness_data[self.happiness_data['Year'] == year]
        data = data.sort_values(by='Ladder score', ascending=False).head(top)
        return data
    
    async def get_data_by_year(self, year: int) -> pd.DataFrame:
        self._require_data()
        return self.happiness_data[self.happiness_data['Year'] == year]
        
    async def get_data_by_country(self, country: str) -> pd.DataFrame:
        self._require_data()
        return self.happiness_data[self.happiness_data["Country name"] == country].sort_values(by='Year', ascending=True)

    async def get_clean_data_for_scatter(self) -> pd.DataFrame:
        self._require_data()
        return self.happiness_data[["Ladder score", "Explained by: Log GDP per capita"]].dropna()
