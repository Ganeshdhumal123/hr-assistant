from assistant import answer

while True:
    question = input("\nSawaal (band karne ke liye Enter): ").strip()
    if not question:
        break
    result = answer(question)
    print("Answer :", result["answer"])
    print("Section:", result["section"])