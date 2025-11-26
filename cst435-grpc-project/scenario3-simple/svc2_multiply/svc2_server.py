# scenario3-simple/svc2_multiply/svc2_server.py
import grpc
from concurrent import futures
import pipeline_pb2
import pipeline_pb2_grpc

SVC3_ADDRESS = "svc3:50053"

class Svc2Servicer(pipeline_pb2_grpc.PipelineServiceServicer):
    def ProcessChunk(self, request, context):
        # Multiply each number by 3 (applied to the full list in simple variant)
        multiplied = [x * 3 for x in request.numbers]

        # Call svc3 and forward processed chunk
        with grpc.insecure_channel(SVC3_ADDRESS) as channel:
            stub = pipeline_pb2_grpc.PipelineServiceStub(channel)
            response = stub.ProcessChunk(pipeline_pb2.ChunkRequest(numbers=multiplied))
        return response

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pipeline_pb2_grpc.add_PipelineServiceServicer_to_server(Svc2Servicer(), server)
    server.add_insecure_port("[::]:50052")
    print("svc2 (multiply x3) running on 50052 (simple)")
    server.start()
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
