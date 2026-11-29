import math
import re
import pandas as pd
import faicons as fa
from shiny import module, reactive, ui
from data.data_con import DataLoader

@module.ui
def form_ui():
    return ui.div(
        ui.card(
            ui.card_header("Personal"),
            ui.div(
                ui.input_text("name", "Enter your name"),
                data_phs_required=True,
            ),
            ui.div(
                ui.input_text(
                    "email",
                    "Enter your email",
                    placeholder="name.surname@phs.scot",
                ),
                data_phs_required=True,
                data_phs_email=True,
            ),
            ui.div(
                ui.input_select(
                    "country",
                    "Choose your country",
                    choices=["", "UK", "USA", "Canada", "Portugal"],
                ),
                data_phs_required=True,
            ),
            ui.div(
                ui.input_numeric("age", "Enter your age", value=18, min=18, max=75, step=1),
                data_phs_required=True,
                data_phs_min="18",
                data_phs_max="75",
            ),
        ),
        ui.card(
            ui.card_header("Ratings"),
            ui.input_slider("efficiency", "Efficiency", min=1, max=5, value=5),
            ui.input_slider("accessibility", "Accessibility", min=1, max=5, value=5),
            ui.input_slider("theme", "Theme", min=1, max=5, value=5),
        ),
        ui.div(
            ui.input_action_button(
                "submit",
                "Submit",
                icon=fa.icon_svg("paper-plane"),
                class_="submit-button",
                disabled=True,
                data_phs_submit=True,
            ),
        ),
        class_="survey-form",
        data_phs_form=True,
    )

@module.server
def form_server(input, output, session, data_loader: DataLoader):
    def clean_input():
        ui.update_text("name", value="", session=session)
        ui.update_text("email", value="", session=session)
        ui.update_select("country", selected="", session=session)
        ui.update_numeric("age", value=18, session=session)
        ui.update_slider("efficiency", value=5, session=session)
        ui.update_slider("accessibility", value=5, session=session)
        ui.update_slider("theme", value=5, session=session)
    
    @reactive.effect
    @reactive.event(input.submit)
    async def save_to_duckdb():
        name = str(input.name()).strip()
        email = str(input.email()).strip()
        country = str(input.country()).strip()
        age = input.age()

        email_is_valid = re.fullmatch(
            r"[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)+@phs\.scot",
            email,
            flags=re.IGNORECASE,
        )
        age_is_valid = (
            isinstance(age, (int, float))
            and not isinstance(age, bool)
            and math.isfinite(float(age))
            and 18 <= float(age) <= 75
        )

        if not name or not email_is_valid or not country or not age_is_valid:
            ui.notification_show("Please complete all required fields.")
            return

        df = pd.DataFrame([{
            "name": name,
            "email": email,
            "country": country,
            "age": age,
            "efficiency": input.efficiency(),
            "accessibility": input.accessibility(),
            "theme": input.theme(),
        }])

        await data_loader.save_form_data(df)
        clean_input()
        ui.modal_show(ui.modal("Form submitted, thank you!"))
