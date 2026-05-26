FROM python:3.12-slim
WORKDIR /app
COPY gong_mcp.py .
RUN pip install fastmcp httpx python-dotenv
EXPOSE 8000
CMD ["python3", "gong_mcp.py"]