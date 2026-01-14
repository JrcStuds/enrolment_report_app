from openpyxl import load_workbook, Workbook
from datetime import datetime, timedelta


# wb -> data sheet
def compile_data(wb: Workbook):
    ws = wb.active
    # { month:[year, [date, date, date]], ... }
    l = {}

    # start at row 2 (first date) and jump by 6 (6 rooms)
    for i in range(2, ws.max_row, 6):
        # get date associated with week, and it's month depending on the wednesday
        date_cell = ws[f"B{i}"].value
        date_cell_month = (date_cell+timedelta(days=2)).month

        # add any keys that aren't there already
        if date_cell_month not in l.keys():
            l[date_cell_month] = [date_cell.year, []]

        l[date_cell_month][1].append(date_cell)

    # disregard the month if it doesn't have at least 3 weeks
    months_to_delete = []
    for month in l.keys():
        if len(l[month][1]) < 3:
            months_to_delete.append(month)
    for month in months_to_delete: del l[month]

    return l


# data -> the compiled data -> { month:[year, [date, date, date]], ... }
# wb -> 'template.xlsx'
def create_month_sheets(data: dict, wb: Workbook):
    
    # loop over every month in the compiled data
    for month in data.keys():

        # disregard the month if it doesn't have at least 3 weeks
        if len(data[month][1]) < 3: continue

        # copy the template corresponding to the amount of weeks in the month
        ws = wb.copy_worksheet(wb[f'{len(data[month][1])}'])

        datetime_obj = datetime(
            year=data[month][0],
            month=month,
            day=1
        )
        ws.title = datetime_obj.strftime("%b-%y")

        # fill in dates of weeks
        # loop over every week (datetime) in the month currently selected
        for i, date in enumerate(data[month][1]):
            columns = ['D', 'E', 'F', 'G', 'H']
            ws[f'{columns[i]}2'] = date.strftime("%#d-%b")

    # delete templates
    del wb['3']
    del wb['4']
    del wb['5']

    return


# data -> the compiled data -> { month:[year, [date, date, date]], ... }
# wb -> 'template.xlsx'
# wb_data -> uncompiled data workbook
def fill_enrolment_numbers(data: dict, wb: Workbook, wb_data:Workbook):
    ws_data = wb_data.active
    
    columns = ['A','B','C','D','E','F','G','H']

    # find the column where the first date starts to begin the counter in the data sheet
    for cell in ws_data['B']:
        if cell.value != data[list(data.keys())[0]][1][0]: continue   # the first date

        c = cell.row   # cursor
        break

    # count over every month
    for month_counter, month in enumerate(data.keys()):
        ws = wb.worksheets[month_counter]

        # go over every week in the month and start a counter (for the columns)
        for week_counter, week in enumerate(data[month][1]):

            # count to 6 (rooms) and add in values vertically, enumerating the counter
            for room_counter in range(6):
                
                # make a list of the values for Mon-Fri, excluding empty values
                week_values = []
                for i in range(3, 8, 1):
                    if ws_data[f'{columns[i]}{c}'].value:
                        week_values.append(ws_data[f'{columns[i]}{c}'].value)

                ws[f'{columns[week_counter+3]}{room_counter+3}'] = sum(week_values)
                c += 1

    return



def process_excel_file(input_path: str, output_path: str, file_name: str):

    wb = load_workbook('./assets/templates.xlsx')
    wb_data = load_workbook(input_path)

    #  data = { month:[year, [date, date, date]], ... }
    data = compile_data(wb=wb_data)

    create_month_sheets(data=data, wb=wb)

    fill_enrolment_numbers(data=data, wb=wb, wb_data=wb_data)


    wb.save(f'{output_path}/{file_name}.xlsx')
    return 200
