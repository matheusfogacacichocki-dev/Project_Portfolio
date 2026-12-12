import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
# import matplotlib.pyplot as plt

app = FastAPI()

# Enable CORS so the browser allows the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Option():
  def stock_price_tree(self):
    stock_price_tree = []
    stock_price_tree.append([self.price_stock_t0])

    for t in range(self.Total_time_steps):
        stock_price_now = [stock_price_tree[t][0]*self.u]
        for i in stock_price_tree[t]:
            stock_price_now.append(i*self.d)
        stock_price_tree.append(stock_price_now)
    return stock_price_tree

  def make_price_tree(self):
    if self.opt_kind == 'European':
      stock_tree = self.stock_price_tree()
      if self.opt_type == 'Call':
        price_at_maturity = np.maximum(np.asarray(stock_tree[-1])-self.strike_k ,0)
      elif self.opt_type == 'Put':
        price_at_maturity = np.maximum(np.asarray(stock_tree[-1])*(-1)+self.strike_k ,0)

      price_tree = [price_at_maturity]

      for t in range(self.Total_time_steps-1,-1,-1):
        price_now = []
        for i in range(len(stock_tree[t])):
          price_now.append(np.exp(-self.interest_rate*self.time_step)*(self.p*price_tree[0][i] + self.q*price_tree[0][i+1]))
        price_tree.insert(0,price_now)
        
      return price_tree
    elif self.opt_kind == 'American':
      stock_tree = self.stock_price_tree()
    # AMERICAN CALL
      if self.opt_type == 'Call':
        price_at_maturity = np.maximum(np.asarray(stock_tree[-1])-self.strike_k ,0)

        #Find all prices for call option
        price_tree = [price_at_maturity]

        for t in range(self.Total_time_steps-1,-1,-1):
          price_now = []
          for i in range(len(stock_tree[t])):
            price_now.append(max(np.exp(-self.interest_rate*self.time_step)*(self.p*price_tree[0][i] + self.q*price_tree[0][i+1]),np.maximum(stock_tree[t][i]-self.strike_k,0)))
          price_tree.insert(0,price_now)
        return price_tree
      
      # AMERICAN PUT
      elif self.opt_type == 'Put':
        price_at_maturity = np.maximum(np.asarray(stock_tree[-1])*(-1)+self.strike_k ,0)

        price_tree = [price_at_maturity]

        for t in range(self.Total_time_steps-1,-1,-1):
          price_now = []
          for i in range(len(stock_tree[t])):
            price_now.append(max(np.exp(-self.interest_rate*self.time_step)*(self.p*price_tree[0][i] + self.q*price_tree[0][i+1]),np.maximum(self.strike_k-stock_tree[t][i],0)))
          price_tree.insert(0,price_now)
        return price_tree

  # def plot(self):
  #     price_tree = self.make_price_tree()
  #     fig, ax = plt.subplots(figsize=(12, 8))
  #     # Plot all nodes
  #     y_axis = []
  #     x_axis = []

  #     for t, prices_at_t in enumerate(price_tree):
  #       for price in prices_at_t:
  #           x_axis.append(t)
  #           y_axis.append(price)

  #     ax.scatter(x_axis, y_axis, color='red', zorder=5, label=f'{self.opt_type} Price')
  #     ax.legend()
  #     ax.set_title(f'Binomial {self.opt_kind} {self.opt_type} Price Tree')
  #     ax.set_xlabel('Time Steps')
  #     ax.set_ylabel('Stock Price')
  #     ax.set_xticks(range(self.Total_time_steps + 1)) # Ensure all time steps are shown on x-axis
  #     ax.grid(True, linestyle='--', alpha=0.7)
  #     plt.show()

  def __str__(self):
    """
    To print out a simple to understand object description
    """
    return f'This is an {self.opt_kind} {self.opt_type} option. With strike price of {self.strike_k} and maturity at t = {self.maturity}'

  def __repr__(self) -> str:
    return f'Option(opt_type = {self.opt_type},opt_kind = {self.opt_kind},price_stock_t0 = {self.price_stock_t0},p = {self.p},d = {self.d},u = {self.u},strike_k = {self.strike_k},maturity = {self.maturity},time_step = {self.time_step},interest_rate = {self.interest_rate})'

  def __init__(self,opt_type,opt_kind,price_stock_t0,d,u,strike_k,maturity,Total_time_steps,interest_rate):
    self.opt_type: str = opt_type
    self.opt_kind: str = opt_kind
    self.price_stock_t0: float = price_stock_t0
    self.d: float = d
    self.u: float = u
    self.strike_k: float = strike_k
    self.maturity: int = maturity
    self.interest_rate: float = interest_rate
    self.Total_time_steps: int = Total_time_steps
    self.time_step: float = maturity/Total_time_steps
    rate_growth = np.exp(interest_rate* self.time_step)
    if not (0<d<rate_growth<u):
      raise ValueError("No-arbitrage condition violated: 0 < d < e^(r*dt) < u")
    self.p: float = (rate_growth-d)/(u-d) # p Needs to be this to not have arbitrage
    self.q: float = 1-self.p



# Define the exact structure of the incoming JSON data
class OptionParameters(BaseModel):
    stock_price_t0: float
    risk_free_rate: float
    strike: float
    maturity: float
    up_factor: float
    down_factor: float
    Total_time_steps: int
    option_type: str
    option_kind: str

# Define the endpoint that catches the POST request
@app.post("/api/calculate-tree")
def calculate_tree(params: OptionParameters):

    try:
      option = Option(opt_type=params.option_type,
                      opt_kind=params.option_kind,price_stock_t0=params.stock_price_t0,
                      d=params.down_factor,u=params.up_factor,strike_k=params.strike,maturity=params.maturity,
                      Total_time_steps=params.Total_time_steps,interest_rate=params.risk_free_rate)
    except ValueError as e:
      raise HTTPException(status_code = 400, detail = str(e))
    # Convert the resulting tree into standard lists so FastAPI can send it
    raw_tree_data = option.make_price_tree()
    json_safe_tree_data = [list(level) for level in raw_tree_data]
    
    return {
        "status": "success",
        "tree_data": json_safe_tree_data
    }


# def main():
#     # Example usage
#     option = Option(opt_type='Put', opt_kind='American', price_stock_t0=100, d=0.9, u=1.1, strike_k=100, maturity=2, Total_time_steps=2, interest_rate=0.05)
#     print(option)
#     print(option.make_price_tree())
#     option.plot()

# if __name__ == "__main__":
#     main()