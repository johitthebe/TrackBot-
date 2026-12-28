# **TrackBot (order-status-agent)**
A Python-based Al assistant that uses Google's Gemini API to identify and execute Python functions through LLM tool calling.

## **Features**
### **Week 1: Order Query Agent**
- Integrated Google Gemini API with function calling using Python
- Built terminal-based order lookup agent with two tools
- Implemented lookup_order_status() and lookup_customer() functions
- Created multi-turn tool execution loop with result feedback
- Used .env to securely store the API key
- Implemented error handling for unknown orders and tool failures
- Added response logging to show function-calling flow
