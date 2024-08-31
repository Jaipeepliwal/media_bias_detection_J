'''
    This script classifies videos as political and non-political based on a threshold value.
'''
import pandas as pd
import re
from transformers import pipeline
import csv
import os

# Function to clean the description
def clean_description(text):
    """
    Clean the description by removing hashtags and unnecessary text.
    """
    pattern = '#\S+'
    cleaned_text = re.sub(pattern, '', str(text))
    pattern2 = r'(Join The Wire\'s Youtube Membership.*)'
    cleaned_description = re.sub(pattern2, '', cleaned_text, flags=re.DOTALL)
    cleaned_description = cleaned_description.replace('\n', ' ').replace('\r', ' ')
    return cleaned_description


input_file_path = '../data/video_info/The_Wire_News.csv'
info_data = pd.read_csv(input_file_path)

# Clean the descriptions
info_data['cleaned_description'] = info_data['description'].apply(clean_description)

# Loading classification model
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

# Define the output file path
output_file_path = os.path.join('../data/filter', os.path.basename(os.path.splitext(input_file_path)[0]) + '_filter.csv')

with open(output_file_path, 'a', newline='') as csvfile:
    fieldnames = list(info_data.columns) + ['political', 'non political', 'topic']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    if csvfile.tell() == 0:
        writer.writeheader()
    
    for index, row in info_data.iterrows():
        text = row['title'] + '\n' + row['cleaned_description']
        candidate_labels = ['political', 'non political']
        
        try:
            cl = classifier(text, candidate_labels)
        except Exception as e:
            print(f"Error processing {text}: {e}")
            continue
        
        result = row.to_dict()
        result.update({
            'political': cl['scores'][cl['labels'].index('political')],
            'non political': cl['scores'][cl['labels'].index('non political')],
            'topic': 'political' if cl['scores'][cl['labels'].index('political')] > 0.8 else 'non political'
        })

        writer.writerow(result)
        print(f"Processed record {index + 1}")

print(f"## Filtered data saved to {output_file_path}")
