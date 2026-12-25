/* =========================================================
   Bright Tutor Academy - Chatbot Client JS
   Operates strictly from chatbot_data.json via /api/chat
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {
  const triggerBtn = document.getElementById("chatbotTriggerBtn");
  const chatWindow = document.getElementById("chatbotWindow");
  const closeBtn = document.getElementById("chatbotCloseBtn");
  const sendBtn = document.getElementById("chatSendBtn");
  const chatInput = document.getElementById("chatInput");
  const messagesContainer = document.getElementById("chatbotMessages");
  const typingIndicator = document.getElementById("chatTyping");
  const quickPills = document.querySelectorAll(".chat-pill");

  if (!triggerBtn || !chatWindow) return;

  // Toggle chatbot window
  triggerBtn.addEventListener("click", function () {
    const isOpen = chatWindow.classList.contains("open");
    if (isOpen) {
      chatWindow.classList.remove("open");
    } else {
      chatWindow.classList.add("open");
      chatInput.focus();
      scrollToBottom();
    }
  });

  closeBtn.addEventListener("click", function () {
    chatWindow.classList.remove("open");
  });

  // Handle Quick Pill Clicks
  quickPills.forEach(pill => {
    pill.addEventListener("click", function () {
      const prompt = this.getAttribute("data-prompt") || this.innerText;
      sendMessage(prompt);
    });
  });

  // Send message on Enter key or Send button click
  sendBtn.addEventListener("click", function () {
    const text = chatInput.value.trim();
    if (text) {
      sendMessage(text);
      chatInput.value = "";
    }
  });

  chatInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
      e.preventDefault();
      const text = chatInput.value.trim();
      if (text) {
        sendMessage(text);
        chatInput.value = "";
      }
    }
  });

  function sendMessage(text) {
    // Append user message
    appendMessage(text, "user");
    showTyping(true);
    scrollToBottom();

    // Call API
    fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ message: text })
    })
      .then(res => res.json())
      .then(data => {
        showTyping(false);
        appendMessage(data.reply, "bot");
        scrollToBottom();
      })
      .catch(err => {
        console.error("Chat error:", err);
        showTyping(false);
        appendMessage("Sorry, there was a connection error. Please try again or contact Head of Academy.", "bot");
        scrollToBottom();
      });
  }

  function appendMessage(htmlContent, sender) {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${sender}`;
    bubble.innerHTML = htmlContent;
    // Insert before typing indicator
    messagesContainer.insertBefore(bubble, typingIndicator);
  }

  function showTyping(show) {
    if (show) {
      typingIndicator.classList.add("active");
    } else {
      typingIndicator.classList.remove("active");
    }
  }

  function scrollToBottom() {
    setTimeout(() => {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 50);
  }
});
