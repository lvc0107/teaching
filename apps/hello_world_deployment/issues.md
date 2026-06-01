
create ECR repository

API Error
User: arn:aws:sts::099554283130:assumed-role/AWSReservedSSO_SystemAdministrator_IT_LAB_24457153ef9cbf9b/MVargas@kopiustech.com is not authorized to perform: ecr:CreateRepository on resource: arn:aws:ecr:us-east-1:099554283130:repository/teaching/deploy1 because no identity-based policy allows the ecr:CreateRepository action


Access denied to iam:ListUsers
You don't have permission to iam:ListUsers. To request access, copy the following text and send it to your AWS administrator. Learn more about troubleshooting access denied errors. 
User: arn:aws:sts::099554283130:assumed-role/AWSReservedSSO_SystemAdministrator_IT_LAB_24457153ef9cbf9b/MVargas@kopiustech.com
Action: iam:ListUsers
On resource(s): arn:aws:iam::099554283130:user/
Context: no identity-based policy allows the action


Create IAM user for GitHub Actions

User: arn:aws:sts::099554283130:assumed-role/AWSReservedSSO_SystemAdministrator_IT_LAB_24457153ef9cbf9b/MVargas@kopiustech.com is not authorized to perform: access-analyzer:ValidatePolicy on resource: arn:aws:access-analyzer:us-east-1:099554283130:* because no identity-based policy allows the access-analyzer:ValidatePolicy action


Failed to create policy ecr_policy.
User arn:aws:sts::099554283130:assumed-role/AWSReservedSSO_SystemAdministrator_IT_LAB_24457153ef9cbf9b/MVargas@kopiustech.com is not authorized to perform: iam:CreatePolicy on resource: policy ecr_policy because no identity-based policy allows the iam:CreatePolicy action


User was not created.
User arn:aws:sts::099554283130:assumed-role/AWSReservedSSO_SystemAdministrator_IT_LAB_24457153ef9cbf9b/MVargas@kopiustech.com is not authorized to perform: iam:CreateUser on resource: arn:aws:iam::099554283130:user/github-actions because no identity-based policy allows the iam:CreateUser action



public DNS:
https://ec2-18-206-85-56.compute-1.amazonaws.com/



NGINX errors:

2026/05/28 02:32:13 [alert] 114865#114865: *15315 1024 worker_connections are not enough while connecting to upstream, client: 127.0.0.1, server: _, request: "GET /health HTTP/1.1", upstream: "http://127.0.0.0:80/health", host: "localhost"
[ec2-user@ip-172-31-46-116 ~]$ 

This error indicates that your Nginx server has run out of available connection slots to handle incoming requests and upstream connections simultaneously.Why This HappensEach client connection uses one slot.Each reverse proxy connection to your upstream uses a second slot.A worker_connections limit of 1024 allows Nginx to handle a maximum of 512 simultaneous proxy requests.Step 1: Increase Connection Limits