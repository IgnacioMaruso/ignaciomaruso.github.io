const express = require('express');
const cors = require('cors');
const { Pool } = require('pg');

const app = express();
app.use(cors());
app.use(express.json());

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

const tables = ['edificios','unidades','inquilinos','reclamos','expensas','multas'];

app.get('/health', async (_req, res) => {
  try {
    await pool.query('select 1');
    res.json({ ok: true });
  } catch (e) {
    res.status(500).json({ ok: false, error: e.message });
  }
});

app.get('/api/db', async (_req, res) => {
  try {
    const db = {};
    for (const t of tables) {
      const { rows } = await pool.query(`SELECT * FROM ${t} ORDER BY created_at ASC`);
      db[t] = rows;
    }
    res.json(db);
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

app.post('/api/:table', async (req, res) => {
  const { table } = req.params;
  if (!tables.includes(table)) return res.status(400).json({ error: 'tabla inválida' });
  const payload = req.body;
  try {
    const cols = Object.keys(payload);
    const vals = Object.values(payload);
    const params = cols.map((_, i) => `$${i + 1}`).join(',');
    const q = `INSERT INTO ${table} (${cols.join(',')}) VALUES (${params}) RETURNING *`;
    const { rows } = await pool.query(q, vals);
    res.status(201).json(rows[0]);
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

const port = process.env.PORT || 3000;
app.listen(port, () => console.log(`API escuchando en :${port}`));
