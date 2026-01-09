### Secure communication for Service Account within GCP services


### Create SA
```bash
gcloud iam service-accounts create frontend-sa \
  --display-name "Frontend Service Account"

gcloud iam service-accounts create backend-sa \
  --display-name "Backend Service Account"

gcloud iam service-accounts create sig-generate-sa \
  --display-name "Sig Generate Service Account"

```



### Assign SA t
```bash
gcloud run services add-iam-policy-binding combo-backend \
  --member=serviceAccount:frontend-sa@lottery-447004.iam.gserviceaccount.com \
  --role=roles/run.invoker \
  --region us-central1

gcloud run services add-iam-policy-binding sig-generate \
  --member=serviceAccount:backend-sa@lottery-447004.iam.gserviceaccount.com \
  --role=roles/run.invoker \
  --region us-central1


```
python -m pytest tests/test_combo.py -v