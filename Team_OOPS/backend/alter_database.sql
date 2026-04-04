-- Run this in your Supabase SQL Editor to append missing columns!

-- Extend the existing interviews table
ALTER TABLE interviews 
ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES users(id),
ADD COLUMN IF NOT EXISTS round_type TEXT DEFAULT 'mixed',
ADD COLUMN IF NOT EXISTS mode TEXT DEFAULT 'practice',
ADD COLUMN IF NOT EXISTS technical_score NUMERIC DEFAULT 0,
ADD COLUMN IF NOT EXISTS communication_score NUMERIC DEFAULT 0;

-- Extend the existing messages table
ALTER TABLE messages
ADD COLUMN IF NOT EXISTS agent_type TEXT DEFAULT 'HR',
ADD COLUMN IF NOT EXISTS score NUMERIC DEFAULT 0,
ADD COLUMN IF NOT EXISTS topic TEXT;

-- Create Analytical Scores table
CREATE TABLE IF NOT EXISTS scores (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    interview_id UUID REFERENCES interviews(id) ON DELETE CASCADE,
    technical NUMERIC DEFAULT 0,
    communication NUMERIC DEFAULT 0,
    confidence NUMERIC DEFAULT 0,
    hiring_index NUMERIC DEFAULT 0,
    skill_gaps JSONB
);
