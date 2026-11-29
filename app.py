from shiny import App, render, reactive, req, ui
import faicons as fa
import getpass
from pathlib import Path
from data.data_con import DataLoader
from view.myplots import PlotBuilder
from helper.functs import phs_config_get, get_social_urls, get_phs_url, get_ogl_url, get_compliance_list, get_my_www_folder, build_data_context
from modules.home import home_ui, home_server
from modules.happiness import happiness_ui, happiness_server
from modules.happiness import happiness_ui, happiness_server
from modules.geodata import geodata_ui, geodata_server
from modules.form import form_ui, form_server
from modules.information import information_ui, information_server
from modules.chat import chat_ui, chat_server

# important settings
assets_folder = get_my_www_folder()
cfg = phs_config_get(assets_folder / "config" / "default-config.json")

# Define the UI
app_ui = ui.div(
    ui.page_navbar(
        ui.nav_panel(
            ui.span(fa.icon_svg("house"), "Home"),
            home_ui("home"),
            value="home"
        ),
        ui.nav_panel(
            ui.span(fa.icon_svg("chart-line"), "Happiness top 10"),
            happiness_ui("happiness"),
            value="happiness"
        ),
        ui.nav_panel(
            ui.span(fa.icon_svg("map"), "Geodata"),
            geodata_ui("geodata"),
            value="geodata"
        ),
        ui.nav_panel(
            ui.span(fa.icon_svg("database"), "Information"),
            information_ui("information"),
            value="information"
        ),
        ui.nav_spacer(),
        ui.nav_menu(
            ui.span(fa.icon_svg("ellipsis"), "More"),
            ui.nav_control(
                ui.div(
                    ui.span("User:"),
                    ui.div(
                        fa.icon_svg("person-circle-check"),
                        ui.output_text("welcome", inline=True), class_="user-email"
                    )
                )
            ),
            ui.nav_control(
                ui.div(
                    ui.span("theme:"),
                    ui.div(
                        ui.input_select("theme_mode", "",
                            choices={"light": "☀ - Light", "dark": "☾ - Dark"}
                        ),
                        class_="theme-select-container"
                    )
                )
            ),
            
            ui.nav_panel(
                ui.span(fa.icon_svg("codepen"), "Contact"),
                form_ui("form"),
                value="contact"
            ),
            ui.nav_panel(
                ui.span(fa.icon_svg("people-carry-box"), "Help"),
                ui.h2("Help Page"),
                value="help"
            )
        ),
        # Inject Plotly JS globally
        ui.head_content(
            ui.tags.link(rel="icon", href="www/img/phs-logo.svg", type="image/x-icon"),
            # ui.tags.script(src="https://cdn.plot.ly/plotly-4.3.1.min.js"), # online version
            ui.tags.script(src="www/js/plotly-4.3.1.min.js"),
            ui.tags.script(src="www/js/phs-theme-plotly.js"),
            ui.tags.script(src="www/js/phs-footer.js"),
            ui.tags.script(src="www/js/phs-router.js"),
            ui.tags.script(src="www/js/phs-theme-mode.js"),
            ui.tags.script(src="www/js/phs-chat.js"),
            ui.tags.script(src="www/js/phs-form-validation.js"),
            ui.tags.link(rel="stylesheet", href="www/styles/_phs.css"),
            ui.tags.link(rel="stylesheet", href="www/styles/_navbar.css"),
            ui.tags.link(rel="stylesheet", href="www/styles/_footer.css"),
            ui.tags.link(rel="stylesheet", href="www/styles/_value_box.css"),
            ui.tags.link(rel="stylesheet", href="www/styles/_datagrid.css"),
            ui.tags.link(rel="stylesheet", href="www/styles/_chat.css")
        ),
        title=ui.tags.a(
            ui.tags.img(class_ = "phs-navbar-logo", alt="PHS logo"), "",
            href = get_phs_url(cfg),
            target = "_blank",
            class_="navbar-brand"
        ),
        lang="en",
        navbar_options=ui.navbar_options(position="fixed-top"),
        footer=ui.tags.footer(
            ui.div(
                ui.div(
                    ui.div("Shiny Python demo", class_ = "phs-footer-row1-left"),
                    ui.div(
                        *[
                            ui.tags.a(section.get('name_en'), href="#")
                            for name, section in get_compliance_list(cfg).items() if section.get('enabled') is True and section.get('name_en') is not None
                        ], class_="phs-footer-row1-right"),
                    class_="phs-footer-row phs-footer-row1",
                ),
                ui.div(
                    ui.span(
                        ui.tags.a(
                            "publichealthscotland.scot",
                            href = get_phs_url(cfg),
                            target = "_blank",
                            rel = "noopener noreferrer",
                            class_="phs-footer-phs-link"
                        ), class_="left"),
                    ui.span(
                        *[
                            ui.tags.a(fa.icon_svg(name), href=url, target="_blank", class_ = "phs-footer-social-icon")
                            for name, url in get_social_urls(cfg).items()
                        ], class_="phs-footer-row2-right"),
                    class_="phs-footer-row phs-footer-row2",
                ),
                ui.div(
                    ui.div(
                        ui.tags.img(class_="ogl-logo", alt="Open Government Licence logo"),
                        ui.span("All content is available under the ", 
                                ui.tags.a("Open Government Licence",
                                            href = get_ogl_url(cfg),
                                            target = "_blank",
                                            rel = "noopener noreferrer",
                                            class_ = "phs-footer-ogl-link"),
                                ", except where otherwise stated",
                                class_="phs-footer-ogl-text"),
                        class_ = "phs-footer-row3-left"
                    ),
                    ui.div(
                        ui.span(id="app-footer", class_="phs-footer-copyright"),
                        class_ = "phs-footer-row3-right",
                    ),
                    class_="phs-footer-row phs-footer-row3",
                ), class_ = "phs-footer-inner"
            ),
            class_="phs-footer",
            role="contentinfo"
        ),
        id="selected_tab",
        window_title="World Happiness"
    ),
    chat_ui("chatbot")
)

def server(input, output, session):
    username = session.user or getpass.getuser()
    my_data = DataLoader()
    myplots = PlotBuilder()

    data_cache = reactive.Value(None) # cache KPI stats after load
    data_ready = reactive.Value(False)
    # session.on_ended(my_data.close)

    @reactive.effect
    async def _sync_tab_hash():
        # Add tab value to the URL
        await session.send_custom_message("update_hash", req(input.selected_tab()))

    @output
    @render.text
    async def welcome():
        return username

    # @reactive.effect
    # async def _expire_session():
    #     await asyncio.sleep(180)  # wait 1200s, then continue
    #     await session.close()

    # Load data ONCE at session start
    @reactive.effect
    async def _load_data():
        data_ready.set(False)
        await my_data.load_data()
        
        # Cache KPI values once
        data_cache.set({
            "n_rows":   my_data.happiness_data.shape[0],
            "n_cols":   my_data.happiness_data.shape[1],
            "year_max": my_data.happiness_data["Year"].max(),
            "year_min": my_data.happiness_data["Year"].min(),
            "score_max": round(my_data.happiness_data["Ladder score"].max(), 2),
            "score_min": round(my_data.happiness_data["Ladder score"].min(), 2),
            "context": build_data_context(my_data.happiness_data)
        })

        # Data is now ready for the chatbot
        data_ready.set(True)

    async def send_plotly(output_id: str, chart_dict, description: str):
        """Send a Plotly figure to a target HTML container for rendering."""
        chart_dict["target"] = output_id
        if description:
            chart_dict["aria-label"] = description
        await session.send_custom_message("render_plotly_chart", chart_dict)
    
    home_server("home", my_data, myplots, send_plotly, data_ready, data_cache)
    happiness_server("happiness", my_data, myplots, send_plotly, data_ready)
    geodata_server("geodata", my_data, myplots, send_plotly, data_ready)
    information_server("information", my_data, myplots, send_plotly, data_ready)
    form_server("form", my_data)
    chat_server("chatbot", data_ready, data_cache)

app = App(app_ui, server, static_assets={"/www": assets_folder})
