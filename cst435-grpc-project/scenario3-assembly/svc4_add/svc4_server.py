# scenario3-assembly/svc4_add/svc4_server.py
import grpc
from concurrent import futures
import pipeline_pb2
import pipeline_pb2_grpc
from concurrent.futures import ThreadPoolExecutor

SVC5_ADDRESS = "svc5:50055"

class Svc4Servicer(pipeline_pb2_grpc.PipelineServiceServicer):
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=5)

    def ProcessChunk(self, request, context):
        # For assembly variant we handle chunks asynchronously via executor
        future = self.executor.submit(self.handle_chunk, request)
        return future.result()

    def handle_chunk(self, request):
        # Add offset +150 to each number (applied to chunk)
        added = [x + 150 for x in request.numbers]
        with grpc.insecure_channel(SVC5_ADDRESS) as channel:
            stub = pipeline_pb2_grpc.PipelineServiceStub(channel)
            response = stub.ProcessChunk(pipeline_pb2.ChunkRequest(numbers=added))
        return response

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pipeline_pb2_grpc.add_PipelineServiceServicer_to_server(Svc4Servicer(), server)
    server.add_insecure_port("[::]:50054")
    print("svc4 (add 150) running on 50054 (assembly)")
    server.start()
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
