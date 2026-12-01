import time
import numpy as np
from transformers import AutoModelForSequenceClassification,AutoTokenizer
from datasets import load_dataset
from sklearn.metrics import classification_report
import torch
model_path =r"D:\github\llm-prompt-gurad\find_model"
data_path =r'D:\github\llm-prompt-gurad\data\processed\test.jsonl'
model =AutoModelForSequenceClassification.from_pretrained(model_path,num_labels=2)
tokenizer =AutoTokenizer.from_pretrained(model_path)
test_data =load_dataset('json',data_files=data_path,split='train')
model.eval()
intput =tokenizer(
    list(test_data['text']),
    max_length=512,
    return_token_type_ids=True,
    return_attention_mask=True,
    truncation=True,
    return_tensors='pt',
    padding='max_length'
)
old_time =time.time()
with torch.no_grad():
    output=model(**intput)
pred =torch.softmax(output.logits,dim=1)
attack_probs =pred[:,1].cpu().numpy()
label_pred =torch.argmax(pred,dim=1).cpu().numpy()
gailvzhi=attack_probs[:5]
print('分类报告',classification_report(test_data['label'],label_pred))
print('耗时',(time.time()-old_time)* 1000)
print('概率几率',gailvzhi)