# Supabase Connection & Setup Guide

Now that the backend is set up, you will need to configure Supabase to store the extracted data, logs, and processed outputs. Follow these steps to complete the integration.

## 1. Create a Supabase Project
1. Go to [Supabase](https://supabase.com/) and sign up or log in.
2. Click on **New Project**.
3. Select your organization and provide a project name (e.g., `Intervyo-AI`).
4. Enter a strong database password (save this somewhere safe).
5. Choose your preferred region and click **Create new project**. Note that the project will take a couple of minutes to spin up.

## 2. Obtain Your API Keys
To connect the backend to Supabase, you need two pieces of information:
1. Go to your Supabase Dashboard.
2. On the left sidebar, click on **Project Settings** (the gear icon).
3. Click on **API** in the sidebar.
4. You will see your **Project URL** and your **anon/public Key**.

## 3. Update the Backend Environment Variables
Next, connect those keys to the backend.
1. In the `backend` folder, duplicate the `.env.template` file and rename it to `.env`.
   ```bash
   cp backend/.env.template backend/.env
   ```
2. Open the `.env` file and replace the placeholder values with the keys you just copied:
   ```env
   PORT=5000
   SUPABASE_URL=https://xyzcompany.supabase.co
   SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6I...
   ```

## 4. Create the Required Database Tables
For the document parsing logic built in the backend, you'll need the matching SQL table in Supabase.
1. On your Supabase dashboard, go to the **SQL Editor** (icon on the left menu).
2. Click **New query** and run the following SQL command to create the `parsed_documents` table:

```sql
CREATE TABLE parsed_documents (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    file_name TEXT NOT NULL,
    extracted_text TEXT,
    parsed_entities JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

3. Click **Run** to execute the query. You can verify the table was added by checking the **Table Editor** section.

## 5. Test the Connection
1. In your terminal, make sure you are in the `backend` folder.
2. Start the backend server:
   ```bash
   node index.js
   ```
3. You can test the document parsing with an API tool like Postman or simple `curl` by sending a `POST` request to `http://localhost:5000/api/upload` with a `document` file attached as form-data.
4. If successful, you will see the extracted data parsed by NLP logic inside your newly created Supabase database!
