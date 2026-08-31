# Seedcode for Single Model use case using Phase 1 new infrastructure

# Import packages here
import glob
import argparse
import datetime
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# Local paths for input and output data, should not be edited
train_data_input_path = '/opt/ml/processing/input/data/train'
inference_data_input_path = '/opt/ml/processing/input/data/inference'
data_output_path = '/opt/ml/processing/output/data'
metadata_output_path = '/opt/ml/processing/output/metadata'

def collect_input(path, file_format='gz'):
    # Collects the input files and combines them into one dataframe
    all_files = glob.glob(path + f'/**/*.{file_format}', recursive=True)
    df_list = []

    for filename in all_files:
        df_part = pd.read_csv(filename, index_col=None, header=0)
        df_list.append(df_part)
        
    full_frame = pd.concat(df_list, axis=0, ignore_index=True)
    
    return full_frame

def preprocess(input_df):

    target = 'Y'
    x = input_df.drop(columns=[target])
    y = input_df[target]

    # Split the data into train, test and validation split
    x_train, x_test_val, y_train, y_test_val = train_test_split(x, y, test_size=0.2)
    x_test, x_val, y_test, y_val = train_test_split(x_test_val, y_test_val, test_size=0.5)

    # add targets as FIRST COLUMN
    x_train.insert(0, target, y_train)
    x_test.insert(0, target, y_test)
    x_val.insert(0, target, y_val)
        
    return x_train, x_test, x_val

def train(x_train, args): 
    # Add custom code for training models here, including dealing with and passing training params
    params = args        
    model = xgb.XGBRegressor(**params)

    train_x = x_train.iloc[: , 1:].values
    train_y = x_train.iloc[:, 0].values
    
    model.fit(train_x, train_y)
        
    return model

def perf_metrics(model, x_test):
    # Optionally write code here to calculate and save model performance metrics
    
    # This is the format expected by the metadata store, don't change this
    metrics_df = pd.DataFrame(columns=['ProjectName','ModelID','RunName', 'ExecutionDate',
                                       'MetricName','MetricValue'])

    projectName = 'seedcode-xgboost' 
    runName = 'test-1' 
    rundate = datetime.datetime.now()

    # Calculate performance metrics, you can store multiple metrics per model.
    y_pred = model.predict(x_test.iloc[: , 1:].values)
    accuracy = accuracy_score(x_test.iloc[:, 0].values, y_pred)

    metrics_df.loc[0] = projectName,0,runName,rundate,'Accuracy',accuracy

    # Save metadata to csv
    metrics_df.to_csv(f'{metadata_output_path}/metadata.csv.gz', index=False, compression='gzip')
     
def inference(model, args):
    # If you have separate inference data, collect it here.
    inf_df = collect_input(train_data_input_path)
    predictions = model.predict(inf_df)

    # If you'd like to keep parts of the inference dataframe in the outputs, define it here
    base_df = inf_df#.iloc[:,:]

    predictions_df = pd.DataFrame(data=predictions.to_numpy(), columns=['YHAT'])
    concat_df = pd.concat([base_df, predictions_df], axis=1)
    concat_df.to_csv(f'{data_output_path}/model-inference.csv.gz', index=False, compression='gzip')

if __name__ == '__main__':
    
    parser = argparse.ArgumentParser()
    # Read in container environment variables if you have any
    parser.add_argument('--key1', type=int)
    parser.add_argument('--key2', type=str)
    args, _ = parser.parse_known_args()

    input_df = collect_input(train_data_input_path)
    print("Input data collected,", input_df.shape, "shape of dataframe found.")

    x_train, x_test, x_val = preprocess(input_df)
    print("Preprocessing complete,", x_train.shape, "shape of train dataframe created.")

    model = train(x_train, args)
    print("Training complete.")

    perf_metrics(model, x_test)
    print("Performance metrics calculated.")
    
    inference(model, args)
    print("Inference complete, job done.") 