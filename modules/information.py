from shiny import module, render, reactive, req, ui

@module.ui
def information_ui():
    return ui.div(
                ui.card(ui.card_header("happiness data"),
                        ui.output_data_frame("df_table"),
                        full_screen=False
                ),
                class_="phs-data-table"
            )

@module.server
def information_server(input, output, session, my_data, myplots, send_plotly, data_ready):
    @output
    @render.data_frame
    def df_table():
        if not data_ready():
            return
        return render.DataGrid(my_data.happiness_data, 
                                filters=True)
