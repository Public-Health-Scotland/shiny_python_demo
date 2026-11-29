from shiny import module, reactive, req, ui

@module.ui
def happiness_ui():
    return ui.layout_sidebar(
                ui.sidebar(
                    ui.h3("World Happiness top 10"),
                    ui.input_selectize("byear", "Choose", choices=[])
                ),
                ui.div(id="top10_bar", class_="phs-plot-container")
            )

@module.server
def happiness_server(input, output, session, my_data, myplots, send_plotly, data_ready):
    @reactive.effect
    def update_year_choices():
        if not data_ready():
            return
        ui.update_selectize("byear", choices=my_data.dict_years, session=session)

    @reactive.Effect
    async def top10_bar():
        year = int(req(input.byear()))
        data = await my_data.get_top_happiest_countries(year, 10)
        plot, descript = myplots.build_top10_bar(data, year)
        await send_plotly("top10_bar", plot, descript)
