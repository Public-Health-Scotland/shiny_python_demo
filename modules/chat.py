from shiny import module, render, reactive, req, ui

@module.ui
def chat_ui():
    return ui.tags.details(
                ui.tags.summary("Data chat", id="chat_launcher", class_="chat-launcher"),
                ui.card(
                    ui.card_header("Data assistant"),
                    ui.chat_ui("ask_chat"),
                    class_="chat-panel",
                ),
                class_="chat-widget",
            )

@module.server
def chat_server(input, output, session, data_ready, data_cache):
    chat = ui.Chat(id="ask_chat")

    @reactive.effect
    async def _():
        chat_dict = {
                "id": "chat_launcher",
                "enabled": data_ready.get(),
            }
        await session.send_custom_message("setChatState", chat_dict)

    @chat.on_user_submit
    async def _(user_input: str):
        if not data_ready():
            return
        reply = data_cache()
        await chat.append_message(f"Answering {user_input} with context: {reply['context']}")
