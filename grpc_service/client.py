import grpc
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from proto import recommendation_pb2 as pb2
from proto import recommendation_pb2_grpc as pb2_grpc

GRPC_HOST = os.getenv("GRPC_HOST", "localhost")
GRPC_PORT = os.getenv("GRPC_PORT", "50051")

_channel = grpc.insecure_channel(f"{GRPC_HOST}:{GRPC_PORT}")
_stub = pb2_grpc.RecommendationServiceStub(_channel)

def get_similar_articles(target_article_id: int, all_likes: list, current_user_id: int):
    # Конвертируем список из БД в protobuf-сообщения
    proto_likes = [pb2.Like(user_id=l["user_id"], article_id=l["article_id"]) for l in all_likes]

    request = pb2.RecommendationRequest(
                target_article_id=target_article_id, 
                all_likes=proto_likes,
                current_user_id=current_user_id)
    
    try:
        response = []
        stream = _stub.GetRecommendedArticles(request)
        for a in stream:
            response.append({"article_id": a.article_id, "score": a.score})
        return response
    
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.UNIMPLEMENTED:
            print("Method not implemented!")
        if e.code() == grpc.StatusCode.UNAVAILABLE:
            print("Service unavsilible!")       
        return []
