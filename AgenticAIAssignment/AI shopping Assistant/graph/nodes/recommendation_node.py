from graph.state import ShoppingState

products_text = ""

for index, product in enumerate(state["products"], start=1):

    products_text += f"""
Product {index}

Title : {product.title}

Price : {product.price}

Rating : {product.rating}

Reviews : {product.reviews}

Store : {product.source}

Link : {product.link}

---------------------
"""