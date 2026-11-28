import pandas as pd
import numpy as np
import os

files = os.listdir("C:/Users/larat/OneDrive/Desktop/Classes/is507/IS507/training_data")

empty_list = []

for file in files:
    print(file)
    df = pd.read_excel('C:/Users/larat/OneDrive/Desktop/Classes/is507/IS507/training_data/' + file)
    df = df.rename({'UICPD\nReport #':'UICPD Report Number'}, axis=1)
    df = df.rename({'Comments / Nature of Fire':'Comments'}, axis=1)

    split_num = df[df['Incident'].str.startswith('Non-Criminal Incidents')].index[0]
    df_crime = df.iloc[:split_num]
    df_crime = df_crime.drop([0, 1, 2]) 
    df_crime = df_crime.drop(df_crime.tail(2).index)  

    df_not_crime = df.iloc[split_num:]
    df_not_crime = df_not_crime.drop(df_not_crime.head(2).index)

    if (len(df_crime) == 0) & (len(df_not_crime) == 0):
        print('this file has no incidents: ' + file)
        with open("no_incidents.txt", "a") as f:
            f.write(file + '\n')
        continue

    if len(df_crime) > 0:
        df_crime = df_crime.dropna()
        df_crime = df_crime[df_crime.Incident != "Incident"]    
        df_crime['Incident Type'] = "Criminal/Fire"

    if len(df_not_crime) > 0:
        df_not_crime = df_not_crime.dropna()
        df_not_crime = df_not_crime[df_not_crime.Incident != "Incident"]
        df_not_crime['Incident Type'] = 'Non-Criminal'

    df_combine = pd.concat([df_crime, df_not_crime])

    split = df_combine['Location / Bldg #'].str.split('/', expand=True)
    if split.shape[1] == 2:
        split[2] = np.NaN
    if split.shape[1] > 3:
        split = split[[0, 1, 2]]

    df_combine[['Location', 'Building', 'Building Number']] = split
    df_combine = df_combine.drop('Location / Bldg #', axis=1)
    df_combine['Building Number'] = df_combine['Building Number'].apply(lambda x : x.replace('Building', '') if pd.notna(x) else x)
    df_combine['Building Number'] = df_combine['Building Number'].apply(lambda x : x.replace('\n', '') if pd.notna(x) else x)
    df_combine['Date/Time Reported'] = df_combine['Date/Time Reported'].str.replace('/\n', ' ')
    df_combine['Date/Time Reported'] = pd.to_datetime(df_combine['Date/Time Reported'], format='%d %b %y %I:%M %p')
    df_combine['Date/Time Occurred'] = df_combine['Date/Time Occurred'].str.replace('\n', ' ')
    df_combine['Date/Time Occurred'] = df_combine['Date/Time Occurred'].str.replace('–', '-')

    df_incident_multiple_days = df_combine[df_combine['Date/Time Occurred'].str.count('-') == 2]

    if len(df_incident_multiple_days) > 0:
        df_combine = df_combine.drop(df_incident_multiple_days.index)
        df_incident_multiple_days[['temp1', 'temp2']] = df_incident_multiple_days['Date/Time Occurred'].str.split('/', expand=True)
        df_incident_multiple_days[['temp3', 'temp4']] = df_incident_multiple_days['temp1'].str.split('-', expand=True)
        df_incident_multiple_days[['temp5', 'temp6']] = df_incident_multiple_days['temp2'].str.split('-', expand=True)
        df_incident_multiple_days['Date/Time Occurred Start'] = df_incident_multiple_days['temp3'].str.strip() + ' ' + df_incident_multiple_days['temp5'].str.strip()
        df_incident_multiple_days['Date/Time Occurred End'] = df_incident_multiple_days['temp4'].str.strip() + ' ' + df_incident_multiple_days['temp6'].str.strip()
        df_incident_multiple_days = df_incident_multiple_days.drop(['temp1', 'temp2', 'temp3', 'temp4', 'temp5', 'temp6', 'Date/Time Occurred'], axis=1)

    df_combine['Date/Time Occurred'] = df_combine['Date/Time Occurred'].str.replace('/', '')

    split2 = df_combine['Date/Time Occurred'].str.split('-', expand=True)
    split2_shape = df_combine['Date/Time Occurred'].str.split('-', expand=True).shape[1]

    if split2_shape == 1:
            split2[1] = split2[0]

    if len(df_combine) > 0:
        df_combine[['Date/Time Occurred Start', 'Date/Time Occurred End']] = split2
        #df_combine = df_combine.drop('Date/Time Occurred', axis=1)
        if split2_shape > 1:
            df_combine['Date/Time Occurred End'] = df_combine['Date/Time Occurred Start'].apply(lambda x : ' '.join(x.split()[:3])) + ' ' + df_combine['Date/Time Occurred End']
    df_combine = df_combine.drop('Date/Time Occurred', axis=1, errors='ignore')

    df_combine = pd.concat([df_combine, df_incident_multiple_days])
    df_combine['Date/Time Occurred Start'] = df_combine['Date/Time Occurred Start'].replace('Unknown', np.NaN)
    df_combine['Date/Time Occurred Start'] = df_combine['Date/Time Occurred Start'].str.replace('Unknown', '')
    df_combine['Date/Time Occurred End'] = df_combine['Date/Time Occurred End'].str.replace('Unknown', '')
    df_combine['Date/Time Occurred Start'] = pd.to_datetime(df_combine['Date/Time Occurred Start'], format='mixed')
    df_combine['Date/Time Occurred End'] = pd.to_datetime(df_combine['Date/Time Occurred End'], format='mixed')

    df_combine = df_combine.drop('Date/Time Occurred', axis=1, errors='ignore')
    
    empty_list.append(df_combine)

final_df = pd.concat(empty_list)
final_df.to_csv('training_data.csv', index=False)















