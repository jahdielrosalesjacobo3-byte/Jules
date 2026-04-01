import pandas as pd
import numpy as np

def simulate_bitcoin_prices(days, initial_price=40000, volatility=0.6, drift=0.0):
    # Volatilidad diaria y drift diario
    dt = 1/365
    prices = [initial_price]
    for _ in range(1, days):
        # Geometric Brownian Motion
        z = np.random.normal(0, 1)
        price = prices[-1] * np.exp((drift - 0.5 * volatility**2) * dt + volatility * np.sqrt(dt) * z)
        prices.append(price)

    dates = pd.date_range(start=pd.Timestamp.today().normalize(), periods=days)
    df = pd.DataFrame({'Date': dates, 'Price': prices})
    df.set_index('Date', inplace=True)
    return df

def run_trading_simulation():
    # 1. Simular 60 días de precios
    # Usamos una semilla para reproducibilidad si se desea, pero dejaremos que sea aleatorio.
    # np.random.seed(42)
    df = simulate_bitcoin_prices(60)

    # 2. Calcular las medias móviles de 7 y 30 días
    df['SMA_7'] = df['Price'].rolling(window=7).mean()
    df['SMA_30'] = df['Price'].rolling(window=30).mean()

    # 3. Algoritmo de trading "cruce dorado"
    initial_capital = 10000.0
    capital = initial_capital
    bitcoin = 0.0

    print("--- Registro Diario de Operaciones ---")

    for i in range(len(df)):
        date = df.index[i]
        price = df['Price'].iloc[i]
        sma_7 = df['SMA_7'].iloc[i]
        sma_30 = df['SMA_30'].iloc[i]

        # Necesitamos datos anteriores para ver el cruce
        if pd.isna(sma_30) or i == 0:
            continue

        prev_sma_7 = df['SMA_7'].iloc[i-1]
        prev_sma_30 = df['SMA_30'].iloc[i-1]

        # Cruce Dorado: SMA 7 cruza por encima de SMA 30 (Comprar)
        if prev_sma_7 <= prev_sma_30 and sma_7 > sma_30:
            if capital > 0:
                bitcoin_to_buy = capital / price
                print(f"{date.strftime('%Y-%m-%d')}: CRUCE DORADO - Comprando {bitcoin_to_buy:.6f} BTC a ${price:.2f}")
                bitcoin += bitcoin_to_buy
                capital = 0.0

        # Cruce de la Muerte: SMA 7 cruza por debajo de SMA 30 (Vender)
        elif prev_sma_7 >= prev_sma_30 and sma_7 < sma_30:
            if bitcoin > 0:
                capital_to_receive = bitcoin * price
                print(f"{date.strftime('%Y-%m-%d')}: CRUCE DE LA MUERTE - Vendiendo {bitcoin:.6f} BTC a ${price:.2f}")
                capital += capital_to_receive
                bitcoin = 0.0

    # Calcular el valor final de la cartera
    final_price = df['Price'].iloc[-1]
    final_portfolio_value = capital + (bitcoin * final_price)
    rendimiento = ((final_portfolio_value - initial_capital) / initial_capital) * 100

    print("\n--- Rendimiento Final de la Cartera ---")
    print(f"Capital Inicial: ${initial_capital:.2f}")
    print(f"Valor Final de la Cartera: ${final_portfolio_value:.2f}")
    print(f"Rendimiento: {rendimiento:.2f}%")
    print(f"BTC Restante: {bitcoin:.6f} BTC")
    print(f"Efectivo Restante: ${capital:.2f}")

if __name__ == '__main__':
    run_trading_simulation()
