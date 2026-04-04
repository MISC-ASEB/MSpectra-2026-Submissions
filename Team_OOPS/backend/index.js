const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const port = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

const apiRoutes = require('./src/routes/index');

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Intervyo AI Backend running with Multi-Agent support' });
});

app.use('/api/interviews', apiRoutes);

app.listen(port, () => {
  console.log(`Backend server running on port ${port} with multi-agent orchestration ready!`);
});
