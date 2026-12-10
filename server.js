const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const cors = require('cors');
const nodemailer = require('nodemailer');

const app = express();
const PORT = 5000;

app.use(cors());
app.use(express.json());

// Initialize SQLite Database
const db = new sqlite3.Database('./surveillance.db', (err) => {
    if (err) {
        console.error("Error opening database", err.message);
    } else {
        console.log("Connected to SQLite database.");
        db.run(`CREATE TABLE IF NOT EXISTS threats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            camera_id INTEGER,
            threat_type TEXT,
            confidence REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )`);
    }
});

// Configure Nodemailer (Using a reliable transporter service targeting your temp mail)
const transporter = nodemailer.createTransport({
    service: 'gmail',
    auth: {
        user: 'jeetsen218@gmail.com',         // Your sender Gmail address
        pass: 'esxm lrdu trvj mgim'     // Your Gmail App Password
    }
});

async function sendEmailAlert(details) {
    const mailOptions = {
        from: 'jeetsen218@gmail.com',
        to: 'gopafad162@jcaton.com', // <--- Your temporary email address from temp-mail.org
        subject: details.subject,
        text: details.text
    };
    return transporter.sendMail(mailOptions);
}

// API Endpoint to receive detections from Python detector
app.post('/api/v1/threats', async (req, res) => {
    const { camera_id, threat_type, confidence } = req.body;

    const query = `INSERT INTO threats (camera_id, threat_type, confidence, timestamp) VALUES (?, ?, ?, datetime('now'))`;
    db.run(query, [camera_id, threat_type, confidence], async (err) => {
        if (err) {
            return res.status(500).json({ error: err.message });
        }

        // Send email ONLY if it's an UNAUTHORIZED_PERSON
        if (threat_type === 'UNAUTHORIZED_PERSON' && confidence > 0.80) {
            try {
                await sendEmailAlert({
                    subject: `🚨 SECURITY ALERT: Unauthorized Person Detected!`,
                    text: `An unregistered person was detected on Camera #${camera_id} with ${Math.round(confidence * 100)}% confidence at ${new Date().toLocaleString()}.`
                });
                console.log("Email alert successfully sent to temporary inbox!");
            } catch (emailErr) {
                console.error("Failed to send email alert:", emailErr);
            }
        } else {
            console.log("Authorized member logged. Skipping email.");
        }

        res.status(201).json({ message: "Event logged successfully." });
    });
});

// API Endpoint to fetch log history for React Dashboard
app.get('/api/v1/threats', (req, res) => {
    const query = `SELECT * FROM threats ORDER BY id DESC LIMIT 50`;
    db.all(query, [], (err, rows) => {
        if (err) {
            return res.status(500).json({ error: err.message });
        }
        res.json(rows);
    });
});

app.listen(PORT, () => {
    console.log(`Node.js backend server running on http://localhost:${PORT}`);
});