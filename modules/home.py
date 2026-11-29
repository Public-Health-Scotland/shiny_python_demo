from shiny import module, render, reactive, req, ui
import faicons as fa

@module.ui
def home_ui():
    return ui.div(
        ui.layout_column_wrap(
            ui.output_ui("kpi_records"),
            ui.output_ui("kpi_scale"),
            ui.output_ui("kpi_other"),
            class_="phs-kpi-row"
        ),
        
        # First row: 2 cards side by side
        ui.layout_columns(
            ui.card(ui.card_header("Top 3 happiness data distribution",
                    ui.popover(
                        ui.span(
                            fa.icon_svg("ellipsis"),
                            style="position:absolute; top: 5px; right: 7px;",),
                        "Year",
                        ui.input_selectize("ddpieyear", "Choose", choices=[] ))
                    ),
                    ui.div(id="pietop3", class_="phs-plot-container"),
                    full_screen=True
            ),
            ui.card(ui.card_header("Scatter plot"), 
                    ui.div(id="scatterplot", class_="phs-plot-container"), 
                    full_screen=True),
            col_widths=[6, 6]
        ),

        # Second row: 1 card centered
        ui.layout_columns(
            ui.card(ui.card_header("time happiness",
                    ui.popover(
                        ui.span(
                            fa.icon_svg("ellipsis"),
                            style="position:absolute; top: 5px; right: 7px;",),
                        "Select a country",
                        ui.input_selectize("ddCountry", "country", choices=[] ))),
                    ui.div(id="linecountry", class_="phs-plot-container"),
                    full_screen=True),
            col_widths=[12]
        )
    )

@module.server
def home_server(input, output, session, my_data, myplots, send_plotly, data_ready, data_cache):
    @reactive.effect
    def update_year_choices():
        if not data_ready():
            return
        ui.update_selectize("ddpieyear", choices=my_data.dict_years, session=session)
        ui.update_selectize("ddCountry", choices=my_data.country_list, session=session)

    def kpi_value_box(title: str, icon_name: str, message: str, current: float, historical: float):
        # get colour for your icon and current value
        my_kpi_color = "#9B4393"
        return ui.value_box(
            title=title,
            value = ui.div(
                ui.div(
                    *filter(None, [ui.span(f"{historical}") if historical is not None else None]),
                    ui.span(
                        f"/{current}", class_ = "span_current",
                        style=f"color:{my_kpi_color};"
                    ),
                ),
                ui.div("(Historical / Current)", class_ = "div_hist_curr")
            ),
            showcase=fa.icon_svg(icon_name, fill=f"{my_kpi_color} !important"),
            class_="phs-kpi-box",
        )

    @output
    @render.ui
    def kpi_records():
        if not data_ready():
            return
        kpi = data_cache()
        return kpi_value_box("KPI number of records", "database", "(Columns - Rows)", kpi["n_rows"], kpi["n_cols"])

    @output
    @render.ui
    def kpi_scale():
        if not data_ready():
            return
        kpi = data_cache()
        return kpi_value_box("KPI happiness scale", "calendar", "Year (Min - Max)", kpi["year_max"], kpi["year_min"])

    @output
    @render.ui
    def kpi_other():
        if not data_ready():
            return
        kpi = data_cache()
        return kpi_value_box("KPI Title", "face-smile",
                                    "Score (Min - max)", kpi["score_max"], kpi["score_min"])

    @reactive.Effect
    async def pietop3():
        year = int(req(input.ddpieyear()))
        data = await my_data.get_top_happiest_countries(year=year, top=3)
        plot, descript = myplots.build_pietop3(data, year, 3)
        await send_plotly("pietop3", plot, descript)

    @reactive.Effect
    async def scatterplot():
        if not data_ready():
            return
        data = await my_data.get_clean_data_for_scatter()
        plot, descript = myplots.build_scatterplot(data)
        await send_plotly("scatterplot", plot, descript)

    @reactive.Effect
    async def linecountry():
        selected_country = req(input.ddCountry())
        data = await my_data.get_data_by_country(selected_country)
        plot, descript = myplots.build_linecountry(data, selected_country)
        await send_plotly("linecountry", plot, descript)
