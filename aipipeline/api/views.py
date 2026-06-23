from rest_framework.decorators import api_view
from rest_framework.response import Response

from services.llm_router import route_with_llm
from services.pipeline_graph import build_pipeline
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from agents import (data_agent,eda_agent,preprocess_agent,model_agent)
from .models import ChatMessage, Dataset
from django.contrib.auth.models import User

#  LangGraph pipeline (built once)
pipeline = build_pipeline()

from django.core.files import File
import os




from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.core.files import File
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from django.shortcuts import get_object_or_404
from django.http import FileResponse, HttpResponseForbidden

import os

from services.llm_router import route_with_llm
from services.pipeline_graph import build_pipeline
from agents import data_agent, eda_agent, preprocess_agent, model_agent
from .models import ChatMessage, Dataset

#  build pipeline once
pipeline = build_pipeline()


# =========================
#  HELPER: SAVE DATASET (REUSABLE)
# =========================
def save_dataset(user, file_path, parent_dataset, operation, request):
    if not file_path or not os.path.exists(file_path):
        print("❌ FILE NOT FOUND:", file_path)
        return None, None

    with open(file_path, "rb") as f:
        dataset = Dataset.objects.create(
            user=user,
            file=File(f, name=os.path.basename(file_path)),
            parent=parent_dataset,   #  version chain
            operation=operation      #  track operation
        )

    #  secure download endpoint
    file_url = f"/api/dataset/{dataset.id}/download/"

    return dataset, file_url


# =========================
# CHAT API 
# =========================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chat(request):
    user = request.user
    message = request.data.get("message", "")

    # 🔹 save user message
    ChatMessage.objects.create(
        user=user,
        role="user",
        content=message
    )

    # 🔹 get latest dataset (DB = source of truth)
    last_dataset = Dataset.objects.filter(user=user).order_by('-created_at').first()

    dataset_path = None
    if last_dataset:
        try:
            dataset_path = last_dataset.file.path
            if not os.path.exists(dataset_path):
                dataset_path = None
        except:
            dataset_path = None

    user_state = {
        "dataset_path": dataset_path
    }

    print("DATASET:", last_dataset)
    print("PATH:", dataset_path)

    # =========================
    # 🔹 PIPELINE MODE
    # =========================
    if "pipeline" in message.lower():
        state = {
            "user_input": message,
            "user_state": user_state,
            "result": {}
        }

        result = pipeline.invoke(state)

        ChatMessage.objects.create(
            user=user,
            role="assistant",
            content="pipeline executed"
        )

        return Response({
            "reply": "pipeline executed",
            "data": result.get("result", {})
        })

    # =========================
    # 🔹 LLM ROUTING
    # =========================
    route = route_with_llm(message)
    action = route.get("action")
    params = route.get("params", {})

    # =========================
    # 🔹 DATA GENERATION
    # =========================
    if action == "generate_data":
        result = data_agent.run(params)

        dataset, file_url = save_dataset(
            user,
            result.get("file"),
            parent_dataset=None,
            operation="generate_data",
            request=request
        )

        if file_url:
            result["file_url"] = file_url

    # =========================
    # 🔹 EDA
    # =========================
    elif action == "eda":
        if not dataset_path:
            return Response({
                "reply": "please generate dataset first",
                "data": {}
            })

        result = eda_agent.run(params, user_state)

    # =========================
    # 🔹 PREPROCESS
    # =========================
    elif action == "preprocess":
        if not dataset_path:
            return Response({
                "reply": "please generate dataset first",
                "data": {}
            })

        result = preprocess_agent.run(params, user_state)

        dataset, file_url = save_dataset(
            user,
            result.get("file"),
            parent_dataset=last_dataset,   # 🔥 lineage
            operation="preprocess",
            request=request
        )

        if file_url:
            result["file_url"] = file_url

    # =========================
    # 🔹 MODEL
    # =========================
    elif action == "model":
        if not dataset_path:
            return Response({
                "reply": "please generate dataset first",
                "data": {}
            })

        result = model_agent.run(params, user_state)

    else:
        result = {"message": "unknown action"}

    # 🔹 save assistant message
    ChatMessage.objects.create(
        user=user,
        role="assistant",
        content=result.get("message", "")
    )

    return Response({
        "reply": result.get("message"),
        "data": result,
        "route": route
    })

@api_view(['POST'])
def login_view(request):
    username = request.data.get("username")
    password = request.data.get("password")

    user = authenticate(username=username, password=password)

    if user:
        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "user_id": user.id
        })

    return Response({"error": "invalid credentials"}, status=401)



@api_view(['POST'])
def signup_view(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if User.objects.filter(username=username).exists():
        return Response({"error": "user exists"}, status=400)

    user = User.objects.create_user(
        username=username,
        password=password
    )

    return Response({"message": "user created"})