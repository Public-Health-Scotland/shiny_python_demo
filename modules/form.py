import math
import re
from pathlib import Path
import pandas as pd
import faicons as fa
from shiny import module, reactive, ui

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
            ui.card_header("Income"),
            ui.div(
                ui.input_numeric(
                    "income",
                    "Enter your income",
                    value=0,
                    min=0.01,
                    step=0.01,
                ),
                data_phs_required=True,
                data_phs_min="0.01",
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
def form_server(input, output, session):
    def clean_input():
        ui.update_text("name", value="", session=session)
        ui.update_text("email", value="", session=session)
        ui.update_select("country", selected="", session=session)
        ui.update_numeric("age", value=18, session=session)
        ui.update_numeric("income", value=0, session=session)
        ui.update_slider("efficiency", value=5, session=session)
        ui.update_slider("accessibility", value=5, session=session)
        ui.update_slider("theme", value=5, session=session)
    
    @reactive.effect
    @reactive.event(input.submit)
    def save_to_csv():
        name = str(input.name()).strip()
        email = str(input.email()).strip()
        country = str(input.country()).strip()
        age = input.age()
        income = input.income()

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
        income_is_valid = (
            isinstance(income, (int, float))
            and not isinstance(income, bool)
            and math.isfinite(float(income))
            and income > 0
        )

        if not name or not email_is_valid or not country or not age_is_valid or not income_is_valid:
            ui.notification_show("Please complete all required fields.")
            return

        df = pd.DataFrame([{
            "name": name,
            "email": email,
            "country": country,
            "age": age,
            "income": income,
            "efficiency": input.efficiency(),
            "accessibility": input.accessibility(),
            "theme": input.theme(),
        }])

        responses = Path("./responses.csv")
        df.to_csv(responses, mode="a", header=not responses.exists(), index=False)
        clean_input()
        ui.modal_show(ui.modal("Form submitted, thank you!"))
