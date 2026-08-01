from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.database import get_db
from models.user import User
from models.chat import Conversation, Message
from models.patient import Patient
from schemas.chat import ChatQuery, ConversationResponse, MessageResponse
from auth.jwt import get_current_user
from services.ai_service import ai_service
from typing import List

router = APIRouter(prefix="/chat", tags=["AI Chat System"])

@router.post("/query")
async def chat_query(
    query: ChatQuery,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # If no conversation_id, create a new conversation
    if not query.conversation_id:
        conversation = Conversation(
            user_id=current_user.id,
            title=query.query[:50] + "..." if len(query.query) > 50 else query.query
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        conv_id = conversation.id
    else:
        conv_id = query.conversation_id
        conversation = db.query(Conversation).filter(
            Conversation.id == conv_id, Conversation.user_id == current_user.id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

    # Save User message
    user_msg = Message(conversation_id=conv_id, role="user", message=query.query)
    db.add(user_msg)
    
    # Fetch Patient Profile for Context
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    patient_dict = {
        "Name": patient.name if patient.name else "",
        "Gender": patient.gender if patient.gender else "",
        "Conditions": patient.conditions if patient.conditions else "",
        "Allergies": patient.allergies if patient.allergies else "",
        "Medications": patient.medications if patient.medications else "",
    } if patient else None

    # Fetch Conversation History
    history = [{"role": msg.role, "message": msg.message} for msg in conversation.messages] if conversation and hasattr(conversation, 'messages') else []

    # Get AI Response with Context Injection
    ai_response_text = await ai_service.get_response(query.query, patient_profile=patient_dict, history=history)
    
    # Save AI message
    ai_msg = Message(conversation_id=conv_id, role="ai", message=ai_response_text)
    db.add(ai_msg)
    
    db.commit()
    
    return {
        "conversation_id": conv_id,
        "query": query.query,
        "response": ai_response_text
    }

@router.get("/history", response_model=List[ConversationResponse])
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversations = db.query(Conversation).filter(Conversation.user_id == current_user.id).all()
    return conversations

@router.get("/history/{id}", response_model=ConversationResponse)
def get_chat_history_detail(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == id, Conversation.user_id == current_user.id
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

@router.delete("/history/{id}")
def delete_chat_history(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == id, Conversation.user_id == current_user.id
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    db.delete(conversation)
    db.commit()
    return {"message": "Conversation deleted successfully"}
