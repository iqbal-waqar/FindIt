# AWS setup (RDS MySQL + S3)

## 1. RDS - MySQL in the cloud
1. AWS console -> **RDS -> Create database -> MySQL -> Free tier template**.
2. Instance: `db.t4g.micro` (or `db.t3.micro`), 20 GB storage.
3. Set a master username and password.
4. **Connectivity -> Public access: Yes**.
5. After it is created, open its **security group -> Inbound rules -> Add rule**:
   type *MySQL/Aurora*, port 3306, source *My IP* (add each teammate's IP).
6. Copy the **Endpoint** into `.env`:

```
DB_HOST=findit.xxxxxxxx.region.rds.amazonaws.com
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=your-password
DB_NAME=findit
```

7. Create the tables: `python database/setup_db.py --seed`

Stop the instance when you are not working to save credits (RDS restarts it by
itself after 7 days).

## 2. S3 - item photos
1. **S3 -> Create bucket**, e.g. `findit-item-images-yourname`. Keep "Block all public access" ON.
   The app reads photos with its own keys, so the bucket stays private.
2. Note the bucket's region (e.g. `us-east-1`).

## 3. IAM - access keys for the app
1. **IAM -> Users -> Create user** `findit-app` (no console access).
2. Attach this inline policy (replace the bucket name):

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"],
    "Resource": "arn:aws:s3:::findit-item-images-yourname/*"
  }]
}
```

3. **Security credentials -> Create access key -> Application running outside AWS**.
4. Put the values in `.env`:

```
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
S3_BUCKET_NAME=findit-item-images-yourname
```

Never commit `.env` to GitHub. Set a budget alert under **Billing -> Budgets**.

If the S3 values are empty the app stores photos in `local_uploads/` on the
computer it runs on. That is fine for development, but other computers will
not see those photos.
