-- SQL Script to setup the full AI Interview Intelligence Platform Database
-- Supports Multi-Agent, Advanced Analytics, and Resume Matches

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name TEXT,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Resumes Table
CREATE TABLE IF NOT EXISTS resumes (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    parsed_data JSONB, -- extracted skills, experience
    raw_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Job Descriptions Table
CREATE TABLE IF NOT EXISTS job_descriptions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    content TEXT,
    extracted_skills JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Interviews Table (Upgraded)
CREATE TABLE IF NOT EXISTS interviews (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    candidate_name TEXT,
    user_id UUID REFERENCES users(id), -- optionally null for guest flows
    resume_text TEXT,
    job_description TEXT,
    round_type TEXT DEFAULT 'mixed', -- dsa, system_design, mixed
    mode TEXT DEFAULT 'practice', -- practice, real
    status TEXT DEFAULT 'in_progress',
    final_score NUMERIC DEFAULT 0,
    technical_score NUMERIC DEFAULT 0,
    communication_score NUMERIC DEFAULT 0,
    feedback TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 5. Messages / Questions Table (Agent interactions)
CREATE TABLE IF NOT EXISTS messages (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    interview_id UUID REFERENCES interviews(id) ON DELETE CASCADE,
    role TEXT NOT NULL, -- 'system', 'agent', 'candidate'
    agent_type TEXT DEFAULT 'HR', -- 'HR', 'Technical', 'SystemDesign'
    content TEXT NOT NULL,
    score NUMERIC DEFAULT 0, -- Individual answer score
    topic TEXT, -- Skill being evaluated
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. Analytical Scores and Rankings
CREATE TABLE IF NOT EXISTS scores (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    interview_id UUID REFERENCES interviews(id) ON DELETE CASCADE,
    technical NUMERIC DEFAULT 0,
    communication NUMERIC DEFAULT 0,
    confidence NUMERIC DEFAULT 0,
    hiring_index NUMERIC DEFAULT 0,
    skill_gaps JSONB
);
