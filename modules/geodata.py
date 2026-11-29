from shiny import module, reactive, req, ui

@module.ui
def geodata_ui():
    return ui.layout_sidebar(
                ui.sidebar(
                    ui.h3("Map plot"),
                    ui.input_selectize("mapyear", "Choose", choices=[])
                ),
                ui.div(id="happiness_map", class_="phs-plot-container")
            )

@module.server
def geodata_server(input, output, session, my_data, myplots, send_plotly, data_ready):
    @reactive.effect
    def update_year_choices():
        if not data_ready():
            return
        ui.update_selectize("mapyear", choices=my_data.dict_years, session=session)

    @reactive.Effect
    async def happiness_map():
        year = int(req(input.mapyear()))
        data = await my_data.get_data_by_year(year)
        plot, descript = myplots.build_happiness_map(data, year)
        await send_plotly("happiness_map", plot, descript)
