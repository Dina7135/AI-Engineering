import React, { useState, useRef, useEffect } from 'react';
import { Bot, User, Send, RotateCcw, Sparkles, Settings, ChevronDown, AlertCircle } from 'lucide-react';

interface Message {
  id: string;
  text: string;
  isBot: boolean;
  timestamp: Date;
  isError?: boolean;
}

interface ApiResponse {
  answer: string;
  success: boolean;
  error?: string;
}

const quickQuestions = [
  "איך מפעילים את המכשיר?",
  "איזה בגדים אפשר לקפל?", 
  "מה עושים אם זה לא עובד?",
  "כמה זמן לוקח לקפל?",
  "איך מנקים את המכשיר?"
];

// API Configuration - using environment variable
const API_CONFIG = {
  endpoint: "http://localhost:8000/api/chat",
  timeout: 10000, // 10 seconds
  headers: {
    'Content-Type': 'application/json',
    // Add your API key here if needed
    // 'Authorization': 'Bearer YOUR_API_KEY'
  }
};

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: 'שלום! 👋 אני עוזר הלקוחות הוירטואלי של FoldMaster 3000. אני כאן לעזור לכם עם כל השאלות על המכשיר החדשני שלנו לקיפול כביסה! איך אוכל לעזור לכם היום?',
      isBot: true,
      timestamp: new Date()
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showQuickQuestions, setShowQuickQuestions] = useState(true);
  const [apiError, setApiError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const callChatAPI = async (question: string, conversationHistory?: Message[]): Promise<ApiResponse> => {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.timeout);

      const requestBody = {
        question: question,
        product: 'FoldMaster 3000',
        language: 'hebrew',
        timestamp: new Date().toISOString(),
        ...(conversationHistory && {
          conversation_history: conversationHistory.map(msg => ({
            role: msg.isBot ? 'assistant' : 'user',
            content: msg.text,
            timestamp: msg.timestamp.toISOString()
          }))
        })
      };

      const response = await fetch(API_CONFIG.endpoint, {
        method: 'POST',
        headers: API_CONFIG.headers,
        body: JSON.stringify(requestBody),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      return {
        answer: data.answer || data.response || 'מצטער, לא קיבלתי תשובה מהשרת.',
        success: true
      };

    } catch (error) {
      console.error('API Error:', error);
      
      if (error instanceof Error) {
        if (error.name === 'AbortError') {
          return {
            answer: '',
            success: false,
            error: 'הבקשה נכשלה בגלל timeout. אנא נסו שוב.'
          };
        }
        return {
          answer: '',
          success: false,
          error: `שגיאה בחיבור לשרת: ${error.message}`
        };
      }
      
      return {
        answer: '',
        success: false,
        error: 'שגיאה לא צפויה. אנא נסו שוב מאוחר יותר.'
      };
    }
  };

  const getFallbackResponse = (userMessage: string): string => {
    const lowerMessage = userMessage.toLowerCase();
    
    // Basic fallback responses when API is unavailable
    if (lowerMessage.includes('שלום') || lowerMessage.includes('היי') || lowerMessage.includes('בוקר טוב')) {
      return 'שלום רב! 😊 אני מנסה להתחבר לשרת כדי לתת לכם את התשובה הטובה ביותר. אנא נסו שוב בעוד רגע.';
    }

    if (lowerMessage.includes('תודה') || lowerMessage.includes('תזכו למצוות')) {
      return 'בכיף! 🌟 למרות שיש לי בעיה טכנית זמנית, אני שמח שיכולתי לעזור. נסו שוב בעוד כמה דקות.';
    }

    return 'מצטער, יש לי בעיה זמנית בחיבור לשרת. 🔧 אנא נסו שוב בעוד כמה רגעים או פנו לתמיכה הטכנית שלנו לעזרה מיידית.';
  };

  const sendMessage = async (text: string) => {
    if (!text.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: text.trim(),
      isBot: false,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsTyping(true);
    setShowQuickQuestions(false);
    setApiError(null);

    try {
      // Call the API
      const apiResponse = await callChatAPI(text.trim(), messages);
      
      let botResponse: string;
      let isError = false;

      if (apiResponse.success) {
        botResponse = apiResponse.answer;
      } else {
        botResponse = apiResponse.error || getFallbackResponse(text);
        isError = true;
        setApiError(apiResponse.error || 'שגיאה בחיבור לשרת');
      }

      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: botResponse,
        isBot: true,
        timestamp: new Date(),
        isError: isError
      };

      setIsTyping(false);
      setMessages(prev => [...prev, botMessage]);

    } catch (error) {
      setIsTyping(false);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: getFallbackResponse(text),
        isBot: true,
        timestamp: new Date(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
      setApiError('שגיאה בחיבור לשרת');
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(inputText);
  };

  const clearChat = () => {
    setMessages([
      {
        id: '1',
        text: 'שלום! 👋 אני עוזר הלקוחות הוירטואלי של FoldMaster 3000. איך אוכל לעזור לכם היום?',
        isBot: true,
        timestamp: new Date()
      }
    ]);
    setShowQuickQuestions(true);
    setApiError(null);
  };

  const retryLastMessage = () => {
    const lastUserMessage = messages.filter(m => !m.isBot).pop();
    if (lastUserMessage) {
      sendMessage(lastUserMessage.text);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50" dir="rtl">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl text-white">
                <Bot className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-800">FoldMaster 3000</h1>
                <div className="flex items-center gap-2">
                  <p className="text-sm text-gray-600">עוזר הלקוחות החכם שלך</p>
                  {apiError && (
                    <div className="flex items-center gap-1 text-xs text-red-600">
                      <AlertCircle className="w-3 h-3" />
                      <span>בעיה בחיבור</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
            <button
              onClick={clearChat}
              className="p-2 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-100 transition-colors"
              title="נקה שיחה"
            >
              <RotateCcw className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 py-6">
        <div className="bg-white/60 backdrop-blur-sm rounded-2xl shadow-xl border border-white/50 overflow-hidden">
          
          {/* Chat Messages */}
          <div className="h-[500px] overflow-y-auto p-6 space-y-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.isBot ? 'justify-start' : 'justify-end'}`}
              >
                {message.isBot && (
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.isError 
                      ? 'bg-gradient-to-r from-red-500 to-orange-500' 
                      : 'bg-gradient-to-r from-blue-500 to-purple-600'
                  }`}>
                    {message.isError ? (
                      <AlertCircle className="w-4 h-4 text-white" />
                    ) : (
                      <Bot className="w-4 h-4 text-white" />
                    )}
                  </div>
                )}
                
                <div className={`max-w-[75%] ${
                  message.isBot 
                    ? message.isError 
                      ? 'bg-red-50 border-red-200' 
                      : 'bg-white border-gray-200'
                    : 'bg-gradient-to-r from-blue-500 to-purple-600 border-transparent'
                } rounded-2xl px-4 py-3 shadow-sm border`}>
                  <p className={`text-sm leading-relaxed whitespace-pre-line ${
                    message.isBot 
                      ? message.isError 
                        ? 'text-red-800' 
                        : 'text-gray-800'
                      : 'text-white'
                  }`}>
                    {message.text}
                  </p>
                  <div className={`text-xs mt-2 flex items-center justify-between ${
                    message.isBot 
                      ? message.isError 
                        ? 'text-red-600' 
                        : 'text-gray-500'
                      : 'text-blue-100'
                  }`}>
                    <span>
                      {message.timestamp.toLocaleTimeString('he-IL', { 
                        hour: '2-digit', 
                        minute: '2-digit' 
                      })}
                    </span>
                    {message.isError && (
                      <button
                        onClick={retryLastMessage}
                        className="text-xs text-red-600 hover:text-red-800 underline"
                      >
                        נסה שוב
                      </button>
                    )}
                  </div>
                </div>

                {!message.isBot && (
                  <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-r from-green-500 to-teal-600 rounded-full flex items-center justify-center">
                    <User className="w-4 h-4 text-white" />
                  </div>
                )}
              </div>
            ))}

            {isTyping && (
              <div className="flex gap-3 justify-start">
                <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                  <Bot className="w-4 h-4 text-white" />
                </div>
                <div className="bg-white rounded-2xl px-4 py-3 shadow-sm border border-gray-200">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Questions */}
          {showQuickQuestions && (
            <div className="px-6 py-4 border-t border-gray-200 bg-gray-50/50">
              <div className="flex items-center gap-2 mb-3">
                <Sparkles className="w-4 h-4 text-purple-600" />
                <span className="text-sm font-medium text-gray-700">שאלות נפוצות</span>
                <ChevronDown className="w-4 h-4 text-gray-500" />
              </div>
              <div className="flex flex-wrap gap-2">
                {quickQuestions.map((question, index) => (
                  <button
                    key={index}
                    onClick={() => sendMessage(question)}
                    disabled={isTyping}
                    className="px-3 py-2 bg-white hover:bg-blue-50 text-gray-700 text-sm rounded-lg border border-gray-200 
                      hover:border-blue-300 transition-all duration-200 hover:shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Input Area */}
          <div className="p-6 border-t border-gray-200 bg-white/80">
            <form onSubmit={handleSubmit} className="flex gap-3">
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="הקלידו את השאלה שלכם כאן..."
                className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 
                  focus:ring-blue-500 focus:border-transparent text-gray-800 placeholder-gray-500"
                disabled={isTyping}
              />
              <button
                type="submit"
                disabled={isTyping || !inputText.trim()}
                className="px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-xl hover:from-blue-600 
                  hover:to-purple-700 disabled:opacity-50 transition-all duration-200 flex items-center gap-2 shadow-lg 
                  hover:shadow-xl disabled:cursor-not-allowed"
              >
                <Send className="w-4 h-4" />
                <span className="hidden sm:inline">שלח</span>
              </button>
            </form>
            
            {/* API Status */}
            {apiError && (
              <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                <div className="flex items-center gap-2 text-sm text-red-700">
                  <AlertCircle className="w-4 h-4" />
                  <span>בעיה בחיבור לשרת: {apiError}</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-sm text-gray-600">
          <p>🤖 מופעל בטכנולוגיית בינה מלאכותית | FoldMaster 3000 - המכשיר החכם לקיפול כביסה</p>
          <p className="text-xs mt-1 text-gray-500">
            להגדרת ה-API, עדכנו את ה-endpoint ב-API_CONFIG
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
