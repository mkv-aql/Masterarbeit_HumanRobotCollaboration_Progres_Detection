from class_HMM_V1 import TaskPredictor

# Train a model
predictor = TaskPredictor(task_list_path='Task_list_1.json', model_type=0)
print("model type: ", predictor.model_type)

name = f'trained_hmm_model_LRMulti.joblib'

# Save it to disk
predictor.save(name)

# Later, load it again
loaded_predictor = TaskPredictor.load(name, task_list_path='Task_list_1.json')

# Predict from action batches
sample_input = [['Reach', 'Grasp'], ['Move', 'Release']]
prediction = loaded_predictor.predict(sample_input)

print("Predicted tasks:", prediction)