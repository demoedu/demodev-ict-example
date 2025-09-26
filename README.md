```sh
curl -X POST http://localhost:8000/chat \
    -H "Content-Type: application/json" \
    -d '{
      "message": "안녕하세요"
    }'

{"response":"안녕하세요!","thread_id":"default"}%

curl -X POST http://localhost:8000/chat \
    -H "Content-Type: application/json" \
    -d '{
      "message": "반갑습니다!"
    }'

{"response":"반갑습니다! 저도 만나서 반갑습니다. 무엇을 도와드릴까요? 😊","thread_id":"default"}%
```

```shell
pip freeze > requirements.txt
vercel --prod

curl -X POST "https://demodev-ict-example.vercel.app/chat" \
    -H "Content-Type: application/json" \
    -d '{
      "message": "반갑습니다!"
    }'
{"response":"네, 반갑습니다! 무엇을 도와드릴까요?","thread_id":"default"}%
```
