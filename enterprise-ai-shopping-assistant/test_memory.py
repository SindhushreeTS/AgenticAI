from memory.conversation_memory import *

save(
    "user1",
    "last_search",
    "iPhone 16"
)

print(load("user1","last_search"))

clear("user1")

print(load("user1","last_search"))