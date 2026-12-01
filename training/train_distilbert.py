import numpy as np
from transformers import AutoModelForSequenceClassification,AutoTokenizer,Trainer,DataCollatorWithPadding,TrainingArguments
from sklearn.metrics import accuracy_score,f1_score,recall_score
from datasets import load_dataset
train_data =load_dataset('json',data_files=r'D:\github\llm-prompt-gurad\data\processed\train.jsonl',split='train')
eval_data =load_dataset('json',data_files=r'D:\github\llm-prompt-gurad\data\processed\val.jsonl',split='train')
model_path =r'bert-base-uncased'
tokenizer =AutoTokenizer.from_pretrained(model_path)
model =AutoModelForSequenceClassification.from_pretrained(model_path,num_labels=2)

def token(dataset):
    data_tokenizer =tokenizer(
        list(dataset['text']),
        truncation=True,
        max_length=512,
        return_token_type_ids=True,
        return_attention_mask=True
    )
    return data_tokenizer
train_data =train_data.map(token,batched=True)
eval_data =eval_data.map(token,batched=True)
print('训练集分词完毕,样本条数:',len(train_data))
print('验证集分词完毕,样本条数:',len(eval_data))

def compute_metrics(eval_pred):
    logits,labels =eval_pred
    preds=np.argmax(logits,axis=1)
    acc =accuracy_score(labels,preds)
    f1 =f1_score(labels,preds,zero_division=0)
    recall =recall_score(labels,preds,zero_division=0)
    return {
        "acc":acc,
        "f1":f1,
        "recall":recall
    }
data_collator =DataCollatorWithPadding(
    tokenizer=tokenizer
)
train_arguments =TrainingArguments(
    learning_rate=2e-5,
    num_train_epochs=3,
    logging_steps=10,
    load_best_model_at_end=True,
    metric_for_best_model='f1',
    save_strategy='epoch',
    eval_strategy='epoch',
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    output_dir=r'D:\github\llm-prompt-gurad\output'
)
trainer =Trainer(
    model=model,
    args=train_arguments,
    data_collator=data_collator,
    train_dataset=train_data,
    eval_dataset=eval_data,
    compute_metrics=compute_metrics,
    #保存分词器
    processing_class=tokenizer
)
if __name__ == '__main__':
    trainer.train()
    trainer.save_model(r'C:\Users\wen\PycharmProjects\llm-prompt-gurad\find_model')
    print('微调训练保存完成✅️')