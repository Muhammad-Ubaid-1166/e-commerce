from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .agent_service import process_user_query
from .models import Conversation

def index(request):
    """Main page with chat interface"""
    return render(request, 'shop/index.html')

@csrf_exempt
@require_http_methods(["POST"])
def chat(request):
    """Handle chat requests from the frontend"""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return JsonResponse({'error': 'Message cannot be empty'}, status=400)
        
        # Process the message using the AI agent
        agent_response = process_user_query(user_message)
        
        # Save conversation to database
        try:
            conversation = Conversation.objects.create(
                user_message=user_message,
                agent_response=agent_response,
                session_id=str(request.session.session_key or 'anonymous')
            )
        except:
            pass  # Skip DB save if there's an issue
        
        return JsonResponse({
            'response': agent_response
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Server error: {str(e)}'}, status=500)

def chat_history(request):
    """Get chat history"""
    try:
        conversations = Conversation.objects.all()[:10]  # Last 10 conversations
        history = [
            {
                'id': conv.id,
                'user_message': conv.user_message,
                'agent_response': conv.agent_response,
                'timestamp': conv.timestamp.isoformat()
            }
            for conv in conversations
        ]
        return JsonResponse({'history': history})
    except:
        return JsonResponse({'history': []})