const { createClient } = require("@supabase/supabase-js");

const supabase = createClient(
  process.env.SUPABASE_URL,
  process.env.SUPABASE_KEY
);

exports.storeInteraction = async (data) => {
  await supabase.from("interactions").insert([data]);
};