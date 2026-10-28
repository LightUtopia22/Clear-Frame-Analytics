"""Clear Frame Analytics extended regression tests. Run from repository root: python -m pytest tests/test_extended_cfa.py -v"""
from io import BytesIO
from zipfile import BadZipFile
import pandas as pd
import pytest
from components.file_processing import (validate_file,read_csv_file,read_excel_file,process_uploaded_file,FileProcessingError)
from components.data_detection import (detect_dataset_types,detect_column_type,get_columns_requiring_confirmation,get_auto_accepted_columns,AUTO_ACCEPT_THRESHOLD,DATA_TYPES)
from components.data_type_confirmation import (initialize_type_confirmation,get_unresolved_columns,all_data_types_confirmed)
from components.visualization import (CHART_COLORS,get_chart_types,get_color_names,get_numeric_columns,get_chart_elements,create_default_color_map,update_element_color,generate_chart)

class Upload(BytesIO):
    def __init__(self,name,data):
        super().__init__(data)
        self.name=name

def xlsx(df):
    buf=BytesIO()
    df.to_excel(buf,index=False,engine='openpyxl')
    return buf.getvalue()

@pytest.fixture
def sales():
    return pd.DataFrame({'Product':['A','B','A'],'Sales':[10,20,30],'Quantity':[1,2,3]})

@pytest.mark.parametrize('name,extension',[('data.csv','.csv'),('data.CSV','.csv'),('data.xlsx','.xlsx'),('data.XLSX','.xlsx')])
def test_valid_extension(name,extension):
    ext,data=validate_file(Upload(name,b'contents'))
    assert ext==extension and data

@pytest.mark.parametrize('name',["data.txt","data.xls","data.csv.exe","data.json"])
def test_unsupported_extension(name):
    with pytest.raises(FileProcessingError,match='Unsupported'):
        validate_file(Upload(name,b'data'))

def test_none_upload():
    with pytest.raises(FileProcessingError,match='select'):
        validate_file(None)

def test_zero_byte_upload():
    with pytest.raises(FileProcessingError,match='empty'):
        validate_file(Upload('empty.csv',b''))

def test_csv_correct_values(sales):
    actual=process_uploaded_file(Upload('sales.csv',sales.to_csv(index=False).encode()))
    pd.testing.assert_frame_equal(actual,sales)

def test_csv_quotes_and_unicode():
    df = read_csv_file(
    'name,note\n"Caf\u00e9","a,b"\n"Zo\u00eb","quoted ""word"""'.encode("utf-8")
)
    assert df.shape==(2,2) and df.iloc[0,1]=='a,b' and df.iloc[1,1]=='quoted "word"'

def test_csv_missing_values():
    df=read_csv_file(b'a,b\n1,\n2,3')
    assert pd.isna(df.iloc[0,1])

def test_csv_large_rows():
    df=process_uploaded_file(Upload('big.csv',('n\n'+'\n'.join(str(i) for i in range(1000))).encode()))
    assert len(df)==1000

def test_csv_empty_with_headers_rejected():
    with pytest.raises(FileProcessingError,match='empty'):
        process_uploaded_file(Upload('headers.csv',b'a,b\n'))

def test_csv_empty_bytes_rejected():
    with pytest.raises(FileProcessingError):
        process_uploaded_file(Upload('empty.csv',b''))

def test_csv_bad_encoding_rejected():
    with pytest.raises(FileProcessingError,match='CSV'):
        process_uploaded_file(Upload('bad.csv',b'\xff\xfe\xff'))

def test_csv_inconsistent_columns_rejected():
    with pytest.raises(FileProcessingError):
        process_uploaded_file(Upload('bad.csv',b'a,b\n1,2\n3,4,5'))

def test_xlsx_correct_values(sales):
    actual=process_uploaded_file(Upload('sales.xlsx',xlsx(sales)))
    pd.testing.assert_frame_equal(actual,sales)

def test_xlsx_missing_values():
    original=pd.DataFrame({'a':[1,2],'b':[None,3]})
    df=read_excel_file(xlsx(original))
    assert pd.isna(df.iloc[0,1])

def test_xlsx_first_sheet_only():
    buf=BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as writer:
        pd.DataFrame({'first':[1,2]}).to_excel(writer,sheet_name='One',index=False)
        pd.DataFrame({'second':[3]}).to_excel(writer,sheet_name='Two',index=False)
    df=read_excel_file(buf.getvalue())
    assert list(df.columns)==['first']

def test_xlsx_header_only_rejected():
    with pytest.raises(FileProcessingError,match='empty'):
        process_uploaded_file(Upload('empty.xlsx',xlsx(pd.DataFrame(columns=['A','B']))))

def test_xlsx_corrupt_rejected():
    with pytest.raises(FileProcessingError,match='Excel'):
        process_uploaded_file(Upload('broken.xlsx',b'not an excel zip'))

def test_xlsx_wrong_extension_rejected(sales):
    with pytest.raises(FileProcessingError,match='Unsupported'):
        process_uploaded_file(Upload('sales.xls',xlsx(sales)))

def test_type_detection_returns_one_per_column(sales):
    results=detect_dataset_types(sales)
    assert len(results)==len(sales.columns)
    assert {r['column'] for r in results}==set(sales.columns)

def test_type_detection_result_schema():
    result=detect_column_type(pd.Series([1,2,3],name='Count'))
    assert {'column','detected_type','confidence','confidence_percent','auto_accepted','requires_confirmation','reasons'} <= set(result)
    assert result['detected_type'] in DATA_TYPES

def test_type_confidence_range():
    for r in detect_dataset_types(pd.DataFrame({'id':[1,2,3],'email':['a@b.com','c@d.com','e@f.com'],'price':['$1.00','$2.00','$3.00']})):
        assert 0 <= r['confidence'] <= 1
        assert 0 <= r['confidence_percent'] <= 100

def test_type_confidence_flag_consistency():
    for r in detect_dataset_types(pd.DataFrame({'value':[1,2,3],'flag':['yes','no','yes']})):
        assert r['auto_accepted']==(r['confidence']>=AUTO_ACCEPT_THRESHOLD)
        assert r['requires_confirmation']==(not r['auto_accepted'])

def test_type_confirmation_partition():
    results=detect_dataset_types(pd.DataFrame({'a':[1,2,3],'b':['a','b','c']}))
    low=get_columns_requiring_confirmation(results)
    high=get_auto_accepted_columns(results)
    assert len(low)+len(high)==len(results)

def test_type_detection_empty_dataframe():
    assert detect_dataset_types(pd.DataFrame())==[]

@pytest.fixture
def confirmation_results():
    return [{'column':'Age','detected_type':'Integer','auto_accepted':True}, {'column':'Mystery','detected_type':'Text','auto_accepted':False}]

def test_confirmation_initialization(monkeypatch,confirmation_results):
    import streamlit as st
    monkeypatch.setattr(st,'session_state',{})
    initialize_type_confirmation(confirmation_results)
    assert st.session_state['confirmed_data_types']['Age']=='Integer'
    assert st.session_state['type_confirmation_states']['Mystery']['state']=='confirm_assumption'

def test_confirmation_unresolved(monkeypatch,confirmation_results):
    import streamlit as st
    monkeypatch.setattr(st,'session_state',{'confirmed_data_types':{'Age':'Integer'}})
    assert [r['column'] for r in get_unresolved_columns(confirmation_results)]==['Mystery']

def test_confirmation_all_complete(monkeypatch,confirmation_results):
    import streamlit as st
    monkeypatch.setattr(st,'session_state',{'confirmed_data_types':{'Age':'Integer','Mystery':'Text'}})
    assert all_data_types_confirmed(confirmation_results)

def test_confirmation_incomplete(monkeypatch,confirmation_results):
    import streamlit as st
    monkeypatch.setattr(st,'session_state',{'confirmed_data_types':{'Age':'Integer'}})
    assert not all_data_types_confirmed(confirmation_results)

def test_chart_types_six():
    assert set(get_chart_types())=={'Bar Chart','Line Chart','Scatter Plot','Histogram','Pie Chart','Box Plot'}

def test_chart_colors_available():
    assert 'Blue' in get_color_names() and 'Red' in get_color_names()

def test_numeric_column_selection():
    df=pd.DataFrame({'category':['a','b'],'n':[1,2],'m':[1.1,2.2]})
    assert get_numeric_columns(df)==['n','m']

def test_bar_chart_elements(sales):
    assert set(get_chart_elements(sales,'Bar Chart'))=={'A','B'}

def test_line_chart_elements(sales):
    assert set(get_chart_elements(sales,'Line Chart'))=={'Sales','Quantity'}

def test_no_numeric_chart_elements():
    assert get_chart_elements(pd.DataFrame({'a':['x','y']}),'Pie Chart')==[]

def test_default_color_map(sales):
    elements=get_chart_elements(sales,'Pie Chart')
    mapping=create_default_color_map(elements,'Pie Chart')
    assert set(mapping)==set(elements)

def test_color_change_is_individual():
    mapping={'A':CHART_COLORS['Blue'],'B':CHART_COLORS['Blue']}
    update_element_color(mapping,'A','Red')
    assert mapping['A']==CHART_COLORS['Red'] and mapping['B']==CHART_COLORS['Blue']

def test_invalid_color_ignored():
    mapping={'A':CHART_COLORS['Blue']}
    assert update_element_color(mapping,'A','Invisible')==mapping

@pytest.mark.parametrize('chart_type',['Bar Chart','Line Chart','Scatter Plot','Histogram','Pie Chart','Box Plot'])
def test_generate_all_six_chart_types(chart_type,sales):
    fig=generate_chart(sales,chart_type,create_default_color_map(get_chart_elements(sales,chart_type),chart_type))
    try:
        assert fig is not None and len(fig.axes)==1
    finally:
        import matplotlib.pyplot as plt
        if fig is not None: plt.close(fig)

def test_axis_title_customization(sales):
    fig=generate_chart(sales,'Bar Chart',{},'Custom X','Custom Y')
    try:
        assert fig.axes[0].get_xlabel()=='Custom X'
        assert fig.axes[0].get_ylabel()=='Custom Y'
    finally:
        import matplotlib.pyplot as plt
        plt.close(fig)

def test_no_numeric_returns_no_chart():
    assert generate_chart(pd.DataFrame({'word':['a','b']}),'Bar Chart',{}) is None
