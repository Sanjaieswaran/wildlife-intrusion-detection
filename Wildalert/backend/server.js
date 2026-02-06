
const express = require('express');
const mongoose = require('mongoose');
const bodyParser = require('body-parser');
const User = require('./models/user');

const app = express();
const port = 5000;

app.use(bodyParser.json());

// Connect to MongoDB
mongoose.connect('mongodb://localhost/wildlife_alert', { });//useNewUrlParser: true, useUnifiedTopology: true 

const db = mongoose.connection;
db.on('error', console.error.bind(console, 'connection error:'));
db.once('open', function() {
  console.log("Connected to MongoDB");
});

app.post('/api/report-intrusion', async (req, res) => {
    const { animal_type, latitude, longitude } = req.body;

    if (!animal_type || !latitude || !longitude) {
        return res.status(400).send('Missing required fields: animal_type, latitude, longitude');
    }

    const intrusionPoint = {
        type: 'Point',
        coordinates: [longitude, latitude]
    };

    try {
        const usersToAlert = await User.find({
            location: {
                $near: {
                    $geometry: intrusionPoint,
                    $maxDistance: 2000 // 2 kilometers
                }
            }
        });

        usersToAlert.forEach(user => {
            console.log(`ALERT SENT TO USER: ${user.name} at device token ${user.deviceToken}`);
            // Here you would integrate with a real push notification service
        });

        res.status(200).send(`Alert processed for ${animal_type}. Notified ${usersToAlert.length} users.`);
    } catch (error) {
        console.error('Error finding users:', error);
        res.status(500).send('Error processing intrusion report');
    }
});

// Add this simple route to check if server is alive
app.get('/', (req, res) => {
    res.send('WildAlert Backend is Running!');
});

// --- ADD THIS NEW SECTION ---

// Route to Register a User (So we have someone to alert)
app.post('/api/register', async (req, res) => {
    try {
        const { name, deviceToken, latitude, longitude } = req.body;

        // Create a new user with the specific location format
        const newUser = new User({
            name: name,
            deviceToken: deviceToken,
            location: {
                type: 'Point', 
                coordinates: [longitude, latitude] // Note: MongoDB uses [Longitude, Latitude]
            }
        });

        await newUser.save();
        res.status(201).send('User registered successfully!');
    } catch (error) {
        console.error('Error registering user:', error);
        res.status(500).send('Error registering user');
    }
});

app.listen(port, () => {
    console.log(`Server listening at http://localhost:${port}`);
});
