from schemas.product import Product


def search_products(filters):

    category = filters.get("category", "")

    if "laptop" in category.lower():

        return [

            Product(
                title="Lenovo LOQ",
                price="₹79,999",
                rating=4.6,
                source="Amazon",
                link="https://amazon.in"
            ),

            Product(
                title="HP Victus",
                price="₹76,999",
                rating=4.5,
                source="Flipkart",
                link="https://flipkart.com"
            ),

            Product(
                title="ASUS TUF A15",
                price="₹78,499",
                rating=4.7,
                source="Amazon",
                link="https://amazon.in"
            )
        ]

    return []