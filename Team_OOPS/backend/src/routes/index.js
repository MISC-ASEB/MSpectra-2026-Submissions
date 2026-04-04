const express = require('express');
const router = express.Router();
const multer = require('multer');
const interviewController = require('../controllers/interview.controller');

const upload = multer({ dest: 'uploads/' });

router.post('/start', upload.single('resume'), interviewController.startInterview);
router.post('/reply', interviewController.reply);
router.post('/conclude', interviewController.conclude);
router.post('/execute-code', interviewController.executeCode);

module.exports = router;
