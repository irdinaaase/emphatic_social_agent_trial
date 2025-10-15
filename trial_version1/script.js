document.addEventListener("DOMContentLoaded", () => {
  // ------------------------
  // Variables
  // ------------------------
  const alphabets = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
  const words = ["apple", "banana", "cat", "dog", "elephant", "fish"];
  const sentences = [
    "The cat sits on the mat",
    "A dog runs fast",
    "I eat an apple",
    "The fish swims in the tank"
  ];

  let correctAnswer = "";
  let score = 0;
  let currentLevel = 0;
  let lastActivityTime = Date.now();
  let focusStatus = "✅";
  let activityStatus = "✅";
  let model;

  // ------------------------
  // Voice
  // ------------------------
  function speak(text) {
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate = 0.8;
    speechSynthesis.speak(utter);
  }

  // ------------------------
  // Start Level
  // ------------------------
  function startLevel(level) {
    currentLevel = level;
    document.getElementById("level-menu").style.display = "none";
    document.getElementById("game-area").style.display = "block";
    score = 0;
    document.getElementById("score").textContent = `Score: ${score}`;
    newRound();
  }

  // ------------------------
  // New Round
  // ------------------------
  function newRound() {
    const buttonsDiv = document.getElementById("word-buttons");
    const instruction = document.getElementById("instruction");
    buttonsDiv.innerHTML = "";

    if (currentLevel === 1) {
      correctAnswer = alphabets[Math.floor(Math.random() * alphabets.length)];
      instruction.textContent = "Listen and choose the correct letter:";
      speak(`Find the letter ${correctAnswer}`);
      alphabets.forEach(letter => {
        const btn = document.createElement("button");
        btn.textContent = letter;
        btn.onclick = () => checkAnswer(letter);
        buttonsDiv.appendChild(btn);
      });
    }

    else if (currentLevel === 2) {
      correctAnswer = words[Math.floor(Math.random() * words.length)];
      instruction.textContent = "Listen and choose the correct word:";
      speak(`Find the word ${correctAnswer}`);
      words.forEach(word => {
        const btn = document.createElement("button");
        btn.textContent = word;
        btn.onclick = () => checkAnswer(word);
        buttonsDiv.appendChild(btn);
      });
    }

    else if (currentLevel === 3) {
      const sentence = sentences[Math.floor(Math.random() * sentences.length)];
      const wordList = sentence.split(" ");
      correctAnswer = wordList[Math.floor(Math.random() * wordList.length)];
      instruction.textContent = `Find the word "${correctAnswer}" in the sentence:`;
      speak(`Find the word ${correctAnswer}`);
      wordList.forEach(word => {
        const btn = document.createElement("button");
        btn.textContent = word;
        btn.onclick = () => checkAnswer(word);
        buttonsDiv.appendChild(btn);
      });
    }
  }

  // ------------------------
  // Check Answer
  // ------------------------
  function checkAnswer(selected) {
    if (selected === correctAnswer) {
      score++;
      speak("Good job!");
    } else {
      speak("Try again!");
    }
    document.getElementById("score").textContent = `Score: ${score}`;
    newRound();
  }

  // ------------------------
  // Event Listeners
  // ------------------------
  document.getElementById("level1").addEventListener("click", () => startLevel(1));
  document.getElementById("level2").addEventListener("click", () => startLevel(2));
  document.getElementById("level3").addEventListener("click", () => startLevel(3));
  document.getElementById("speak-btn").addEventListener("click", () => speak(correctAnswer));

  // ------------------------
  // Activity Tracker
  // ------------------------
  document.addEventListener("mousemove", () => lastActivityTime = Date.now());
  document.addEventListener("keydown", () => lastActivityTime = Date.now());

  setInterval(() => {
    activityStatus = (Date.now() - lastActivityTime > 5000) ? "❌ Inactive" : "✅";
    updateStatus();
  }, 1000);

  window.onfocus = () => { focusStatus = "✅"; updateStatus(); };
  window.onblur = () => { focusStatus = "❌ Tab inactive"; updateStatus(); };

  function updateStatus() {
    document.getElementById("status").textContent = `Focus: ${focusStatus} | Activity: ${activityStatus}`;
  }

  // ------------------------
  // Camera Focus Tracking
  // ------------------------
  async function startCamera() {
    const video = document.getElementById("camera");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      video.srcObject = stream;
      runFaceDetection(video);
    } catch (err) {
      console.warn("Camera permission denied:", err);
      speak("Please allow camera access for focus tracking.");
    }
  }

  async function runFaceDetection(video) {
    model = await faceLandmarksDetection.load(
      faceLandmarksDetection.SupportedPackages.mediapipeFacemesh
    );
    detectFace(video);
  }

  async function detectFace(video) {
    const predictions = await model.estimateFaces({ input: video });
    focusStatus = (predictions.length > 0) ? "✅" : "❌ Not looking";
    updateStatus();
    requestAnimationFrame(() => detectFace(video));
  }

  startCamera();
});
