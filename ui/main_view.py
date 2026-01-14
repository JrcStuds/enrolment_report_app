import flet as ft
from services.excel_service import process_excel_file

input_path = None
output_path = None

def main_view(page: ft.Page):
    page.title = "Enrolment Report Processor"
    page.vertical_alignment=ft.MainAxisAlignment.CENTER
    page.horizontal_alignment=ft.CrossAxisAlignment.CENTER

    def check_picked_files():
        global input_path
        global output_path

        status.visible = not (bool(input_path) or bool(output_path))
        selected_input_file.visible = bool(selected_input_file.value)
        selected_output_path.visible = bool(selected_output_path.value)
        process_button.visible = bool(input_path) and bool(output_path)
            

    async def handle_pick_files(e: ft.Event[ft.Button]):
        global input_path

        file = await ft.FilePicker().pick_files(allow_multiple=False, allowed_extensions=["xlsx"])
        input_path = file[0].path if file else None
        selected_input_file.value = "Selected Data File: " + file[0].name if file else "Cancelled"

        check_picked_files()

    async def handle_get_directory_path(e: ft.Event[ft.Button]):
        global output_path

        path = await ft.FilePicker().get_directory_path()
        output_path = path if path else None
        selected_output_path.value = "Selected Save Folder: " + path if path else "Cancelled"

        check_picked_files()

    
    def handle_process_excel_file():
        global input_path
        global output_path

        excel_file = process_excel_file(
            input_path=input_path,
            output_path=output_path,
            file_name=file_name.value,
        )

        if excel_file != 200: 
            status.value = "Error"
        if excel_file == 200:
            status.value = "Done!"
        
        input_path = None
        output_path = None
        file_name.value = "Enrolment Report"
        selected_input_file.value = None
        selected_output_path.value = None
        check_picked_files()



    page.add(
        ft.Column(
            [
                file_name := ft.TextField(
                    label="Completed Report Name (Optional)",
                    value="Enrolment Report"
                ),
                ft.Button(
                    "Select the Data File",
                    icon=ft.Icons.UPLOAD_FILE,
                    on_click=handle_pick_files,
                ),
                selected_input_file := ft.Text(visible=False),
                ft.Button(
                    "Select the Download Destination",
                    icon=ft.Icons.FOLDER_OPEN,
                    on_click=handle_get_directory_path,
                ),
                selected_output_path := ft.Text(visible=False),
                process_button := ft.Button(
                    "Process Enrolment Report",
                    icon=ft.Icons.EDIT_DOCUMENT,
                    on_click=handle_process_excel_file,
                    visible=False,
                ),
                status := ft.Text(visible=False),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
    )
