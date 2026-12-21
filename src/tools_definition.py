from google.genai import types

def get_tools_definition() -> list[types.Tool]:
    return [
        types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name="check_order",
                    description="Check the status and details of an order by its ID.",
                    parameters=types.Schema(
                        type="OBJECT",
                        properties={
                            "order_id": types.Schema(
                                type="STRING",
                                description="The order ID in format ORD-1234"
                            )
                        },
                        required=["order_id"]
                    )
                ),
                types.FunctionDeclaration(
                    name="check_stock",
                    description="Check the stock quantity and price of a product by its ID.",
                    parameters=types.Schema(
                        type="OBJECT",
                        properties={
                            "product_id": types.Schema(
                                type="STRING",
                                description="The product ID in format PRD-123"
                            )
                        },
                        required=["product_id"]
                    )
                ),
                types.FunctionDeclaration(
                    name="draft_ticket",
                    description="Create a draft support ticket for an order issue. This does NOT save the ticket permanently.",
                    parameters=types.Schema(
                        type="OBJECT",
                        properties={
                            "order_id": types.Schema(
                                type="STRING",
                                description="The order ID in format ORD-1234"
                            ),
                            "issue_type": types.Schema(
                                type="STRING",
                                enum=["defective", "wrong_item", "late_delivery", "other"],
                                description="The type of issue"
                            ),
                            "summary": types.Schema(
                                type="STRING",
                                description="A brief summary of the issue (5-200 chars)"
                            )
                        },
                        required=["order_id", "issue_type", "summary"]
                    )
                )
            ]
        )
    ]
