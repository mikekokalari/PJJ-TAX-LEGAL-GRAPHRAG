# Google Cloud Project Setup Guide for Vertex AI

Welcome! This guide outlines the steps to connect to our existing Google Cloud project to use Vertex AI. You will not need a credit card for this process.

## Step 1: I Will Grant You Access (Project Owner)

First, I need to add your Google account to our project and grant you the necessary permissions.

1.  I will navigate to the **IAM & Admin** section of the Google Cloud Console.
2.  I will click **"Grant Access"**.
3.  I will add your email address as a new principal.
4.  I will assign you the **"Vertex AI User"** role. This gives you the required permissions to interact with Vertex AI services without granting broader access to the project.

You will receive an email notification once this is complete.

## Step 2: Authenticate Your Local Environment (You)

Next, you need to authenticate your machine to use Google Cloud services.

1.  **Install the Google Cloud CLI** if you haven't already. You can find instructions [here](https://cloud.google.com/sdk/docs/install).

2.  Run the following command in your terminal. This command will open a browser window for you to log in with your Google account.

    ```bash
    gcloud auth application-default login
    ```

    Log in with the same Google account that I granted the "Vertex AI User" role to.

## Step 3: Set the Project ID (You)

Finally, configure the Google Cloud CLI to use our project. I will provide you with the **Project ID**.

Run this command, replacing `[your-project-id]` with the ID I give you:

```bash
gcloud config set project [your-project-id]
```

That's it! Your environment is now configured to use our Google Cloud project for Vertex AI development.
