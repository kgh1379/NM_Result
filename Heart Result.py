import streamlit as st
import pandas as pd

# Sample data structure for multiple patients
patients = {i: {'Height': None, 'Weight': None, 'Rest HR': None, 'Stress HR': None,
                'EDV Rest': None, 'ESV Rest': None, 'EF Rest': None,
                'EDV Stress': None, 'ESV Stress': None, 'EF Stress': None} for i in range(1, 9)}

# Function to load data from session state
def load_patient_data(patient_number):
    if patient_number not in st.session_state:
        st.session_state[patient_number] = patients[patient_number]
    return st.session_state[patient_number]

# Function to save data to session state
def save_patient_data(patient_number, data):
    st.session_state[patient_number] = data

# Define functions for calculations
def calculate_bsa(height, weight):
    if height == 0 or weight == 0:
        return None
    return (height ** 0.3964) * (weight ** 0.5378) * 0.024265

def calculate_indexes(edv, esv, hr, bsa):
    if bsa == 0 or hr == 0:
        return None, None, None, None, None, None
    edv_index = edv / bsa
    esv_index = esv / bsa
    sv = edv - esv
    sv_index = sv / bsa
    co = (sv * hr) / 1000
    co_index = co / bsa
    return edv_index, esv_index, sv, sv_index, co, co_index

# App title
st.title("Myocardial Perfusion Spect Quantitative Results")

# Patient selection
st.sidebar.header("Patient Information")
selected_patient_number = st.sidebar.selectbox("Select Patient Number", range(1, 9))

# Load patient data
patient_data = load_patient_data(selected_patient_number)

# Patient data input section
st.sidebar.header("Enter Patient Data")
patient_data['Height'] = st.sidebar.number_input("Height (cm)", min_value=0, format="%d", key=f"height_{selected_patient_number}", value=patient_data['Height'] if patient_data['Height'] is not None else 0)
patient_data['Weight'] = st.sidebar.number_input("Weight (kg)", min_value=0, format="%d", key=f"weight_{selected_patient_number}", value=patient_data['Weight'] if patient_data['Weight'] is not None else 0)
patient_data['Rest HR'] = st.sidebar.number_input("Rest HR (/min)", min_value=0, format="%d", key=f"rest_hr_{selected_patient_number}", value=patient_data['Rest HR'] if patient_data['Rest HR'] is not None else 0)
patient_data['Stress HR'] = st.sidebar.number_input("Stress HR (/min)", min_value=0, format="%d", key=f"stress_hr_{selected_patient_number}", value=patient_data['Stress HR'] if patient_data['Stress HR'] is not None else 0)

# Manual data entry for EDV, ESV, EF
st.header("")

col2, col3 = st.columns(2)
with col2:
    st.write("REST")
    patient_data['EDV Rest'] = st.number_input("EDV", min_value=0, format="%d", key=f"edv_rest_{selected_patient_number}", value=patient_data['EDV Rest'] if patient_data['EDV Rest'] is not None else 0)
    patient_data['ESV Rest'] = st.number_input("ESV", min_value=0, format="%d", key=f"esv_rest_{selected_patient_number}", value=patient_data['ESV Rest'] if patient_data['ESV Rest'] is not None else 0)
    patient_data['EF Rest'] = st.number_input("EF", min_value=0, format="%d", key=f"ef_rest_{selected_patient_number}", value=patient_data['EF Rest'] if patient_data['EF Rest'] is not None else 0)

with col3:
    st.write("STRESS")
    patient_data['EDV Stress'] = st.number_input("EDV", min_value=0, format="%d", key=f"edv_stress_{selected_patient_number}", value=patient_data['EDV Stress'] if patient_data['EDV Stress'] is not None else 0)
    patient_data['ESV Stress'] = st.number_input("ESV", min_value=0, format="%d", key=f"esv_stress_{selected_patient_number}", value=patient_data['ESV Stress'] if patient_data['ESV Stress'] is not None else 0)
    patient_data['EF Stress'] = st.number_input("EF", min_value=0, format="%d", key=f"ef_stress_{selected_patient_number}", value=patient_data['EF Stress'] if patient_data['EF Stress'] is not None else 0)

# Automatically save data
save_patient_data(selected_patient_number, patient_data)

# Calculate and display results
if st.button("Calculate"):
    bsa = calculate_bsa(patient_data['Height'], patient_data['Weight'])
    if bsa:
        edv_index_rest, esv_index_rest, sv_rest, sv_index_rest, co_rest, co_index_rest = calculate_indexes(patient_data['EDV Rest'], patient_data['ESV Rest'], patient_data['Rest HR'], bsa)
        edv_index_stress, esv_index_stress, sv_stress, sv_index_stress, co_stress, co_index_stress = calculate_indexes(patient_data['EDV Stress'], patient_data['ESV Stress'], patient_data['Stress HR'], bsa)
        
        st.header("Results (Rest and Stress)")

        col2, col3 = st.columns(2)
        with col2:
            st.write("REST")
            st.table(pd.DataFrame({
                "Metric": ["EDV Index (ml/m^2)", "ESV Index (ml/m^2)", "SV (ml)", "SV Index (ml/m^2)", "CO (L/min)", "CO Index (L/min/m^2)", "EF (%)", "BSA (m^2)"],
                "Value": [f"{edv_index_rest:.2f}", f"{esv_index_rest:.2f}", f"{sv_rest:.2f}", f"{sv_index_rest:.2f}", f"{co_rest:.2f}", f"{co_index_rest:.2f}", f"{patient_data['EF Rest']}%", f"{bsa:.2f}"]
            }))

        with col3:
            st.write("STRESS")
            st.table(pd.DataFrame({
                "Metric": ["EDV Index (ml/m^2)", "ESV Index (ml/m^2)", "SV (ml)", "SV Index (ml/m^2)", "CO (L/min)", "CO Index (L/min/m^2)", "EF (%)", "BSA (m^2)"],
                "Value": [f"{edv_index_stress:.2f}", f"{esv_index_stress:.2f}", f"{sv_stress:.2f}", f"{sv_index_stress:.2f}", f"{co_stress:.2f}", f"{co_index_stress:.2f}", f"{patient_data['EF Stress']}%", f"{bsa:.2f}"]
            }))

# Dashboard
st.sidebar.header("Dashboard")
if st.sidebar.button("Show Dashboard"):
    st.header("Dashboard")

    dashboard_data = []
    for i in range(1, 9):
        p_data = patients[i]
        if all(value is not None for value in p_data.values() if isinstance(value, (int, float))):
            bsa = calculate_bsa(p_data['Height'], p_data['Weight'])
            edv_index_rest, esv_index_rest, sv_rest, sv_index_rest, co_rest, co_index_rest = calculate_indexes(p_data['EDV Rest'], p_data['ESV Rest'], p_data['Rest HR'], bsa)
            edv_index_stress, esv_index_stress, sv_stress, sv_index_stress, co_stress, co_index_stress = calculate_indexes(p_data['EDV Stress'], p_data['ESV Stress'], p_data['Stress HR'], bsa)
            
            dashboard_data.append({
                "Patient Number": i,
                "Height": p_data['Height'],
                "Weight": p_data['Weight'],
                "Rest HR": p_data['Rest HR'],
                "Stress HR": p_data['Stress HR'],
                "EDV Index Rest": edv_index_rest,
                "ESV Index Rest": esv_index_rest,
                "SV Rest": sv_rest,
                "SV Index Rest": sv_index_rest,
                "CO Rest": co_rest,
                "CO Index Rest": co_index_rest,
                "EF Rest": p_data['EF Rest'],
                "EDV Index Stress": edv_index_stress,
                "ESV Index Stress": esv_index_stress,
                "SV Stress": sv_stress,
                "SV Index Stress": sv_index_stress,
                "CO Stress": co_stress,
                "CO Index Stress": co_index_stress,
                "EF Stress": p_data['EF Stress'],
                "BSA": bsa
            })

    if dashboard_data:
        dashboard_df = pd.DataFrame(dashboard_data)
       
