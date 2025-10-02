from flask import Flask, render_template, request, redirect, url_for
import boto3
import os

app = Flask(__name__)

# Clients AWS
ec2 = boto3.client('ec2')
s3 = boto3.client('s3')

@app.route('/', methods=['GET', 'POST'])
def index():
    message = ''
    
    # Liste EC2
    ec2_instances = []
    instances = ec2.describe_instances()
    for res in instances['Reservations']:
        for inst in res['Instances']:
            ec2_instances.append(f"{inst['InstanceId']} ({inst['State']['Name']})")
    
    # Liste S3
    s3_buckets = [b['Name'] for b in s3.list_buckets()['Buckets']]
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'create_bucket':
            bucket_name = request.form.get('bucket_name')
            s3.create_bucket(Bucket=bucket_name)
            message = f"Bucket '{bucket_name}' créé !"
        
        elif action == 'delete_bucket':
            bucket_name = request.form.get('bucket_name')
            s3.delete_bucket(Bucket=bucket_name)
            message = f"Bucket '{bucket_name}' supprimé !"
        
        elif action == 'upload_file':
            bucket_name = request.form.get('bucket_name')
            file = request.files['file']
            file.save(file.filename)
            s3.upload_file(file.filename, bucket_name, file.filename)
            message = f"Fichier '{file.filename}' uploadé dans '{bucket_name}' !"
            os.remove(file.filename)
        
        elif action == 'launch_instance':
            response = ec2.run_instances(
                ImageId='ami-xxxxxxxx',  # AMI Ubuntu
                InstanceType='t2.micro',
                MinCount=1,
                MaxCount=1,
                SecurityGroupIds=['sg-xxxxxxx'],  # ton SG
                KeyName='ma_cle_ec2'
            )
            instance_id = response['Instances'][0]['InstanceId']
            message = f"Instance EC2 lancée : {instance_id}"
        
        elif action == 'clone_github':
            repo_url = request.form.get('repo_url')
            repo_name = repo_url.split('/')[-1].replace('.git','')
            if not os.path.exists(repo_name):
                os.system(f'git clone {repo_url}')
            message = f"Repo '{repo_name}' cloné !"
        
        return redirect(url_for('index'))
    
    return render_template('index.html', ec2_instances=ec2_instances,
                           s3_buckets=s3_buckets, message=message)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
