from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Simple Calculator API",
    description="A calculator API supporting addition, subtraction, multiplication, and division",
    version="1.0.0"
)

# Define request model
class CalculatorRequest(BaseModel):
    """Request model for calculator operations"""
    operation: Literal["add", "subtract", "multiply", "divide"] = Field(
        ..., 
        description="The mathematical operation to perform"
    )
    number1: float = Field(..., description="First input number")
    number2: float = Field(..., description="Second input number")

    class Config:
        json_schema_extra = {
            "example": {
                "operation": "add",
                "number1": 10.5,
                "number2": 5.3
            }
        }

# Define response model
class CalculatorResponse(BaseModel):
    """Response model for calculator operations"""
    operation: str = Field(..., description="The operation performed")
    number1: float = Field(..., description="First input number")
    number2: float = Field(..., description="Second input number")
    result: float = Field(..., description="The calculation result")
    message: str = Field(..., description="Success message")

# Root endpoint
@app.get("/")
async def root():
    """Welcome endpoint with API information"""
    return {
        "message": "Welcome to Calculator API",
        "version": "1.0.0",
        "endpoints": {
            "calculate": "/calculate (POST)",
            "health": "/health (GET)",
            "docs": "/docs (GET)"
        }
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "calculator-api"}

# Main calculator endpoint
@app.post("/calculate", response_model=CalculatorResponse)
async def calculate(request: CalculatorRequest):
    """
    Perform a mathematical operation on two numbers.
    
    - **operation**: add, subtract, multiply, or divide
    - **number1**: First input number (float)
    - **number2**: Second input number (float)
    
    Returns the result of the operation.
    """
    try:
        # Perform the calculation based on operation
        if request.operation == "add":
            result = request.number1 + request.number2
        elif request.operation == "subtract":
            result = request.number1 - request.number2
        elif request.operation == "multiply":
            result = request.number1 * request.number2
        elif request.operation == "divide":
            # Handle division by zero
            if request.number2 == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Division by zero is not allowed"
                )
            result = request.number1 / request.number2
        
        # Return the response
        return CalculatorResponse(
            operation=request.operation,
            number1=request.number1,
            number2=request.number2,
            result=result,
            message=f"Successfully performed {request.operation} operation"
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Catch any other unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred: {str(e)}"
        )

# Run the server (only when running the file directly)
if __name__ == "__main__":
    import os
    uvicorn.run(
        "calc_api:app",
        host="0.0.0.0",  # Allows external access
        port=int(os.environ.get("PORT", 8000)),
        reload=False      # Disable auto-reload for production use
    )