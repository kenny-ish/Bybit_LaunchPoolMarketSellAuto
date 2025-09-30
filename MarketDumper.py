import ccxt
import time
import winsound
from datetime import datetime, timedelta

# Bybitの設定
exchange = ccxt.bybit({
    'apiKey': '',
    'secret': '',
    'options': {
        'defaultType': 'spot' 
    }
})

def monitor_and_sell_tokens(tokens_config, end_time):
    while True:
        now = datetime.utcnow()
        if now >= end_time:
            print("End time reached. Stopping the monitor_and_sell_tokens function.")
            break

        try:
            balances = exchange.fetch_balance({'type': 'funding'})
            
            for token, config in tokens_config.items():
                token_balance = balances[token]['free']
                print(f"Current {token} balance in funding account: {token_balance}")

                if token_balance >= config['BAL_MIN']:

                    transfer_amount = token_balance
                    exchange.transfer(token, transfer_amount, 'funding', 'unified')
                    print(f"Transferred {transfer_amount} {token} to unified account")

                    while True:
                        unified_balances = exchange.fetch_balance({'type': 'unified'})
                        unified_token_balance = unified_balances[token]['free']
                        if unified_token_balance >= config['BAL_MIN']:
                            break
                        else:
                            print(f'Waiting for receiving {token}...')
                            time.sleep(0.05)

                    if unified_token_balance > 0:
                        order = exchange.create_market_sell_order(config['TRADING_PAIR'], unified_token_balance)
                        print(f"Sold {unified_token_balance} {token} at market price")
                        print(f"Order details: {order}")
                        winsound.Beep(1200, 500)


            time.sleep(INTERVAL)

        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(INTERVAL)

def main(tokens_config):
    while True:
        now = datetime.utcnow()
        utc_plus_0 = now + timedelta()
        print(f"UTC+0: {utc_plus_0.strftime('%Y-%m-%d %H:%M:%S')}")

        start_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=1, minutes=30)
        if start_time <= now < end_time:
            monitor_and_sell_tokens(tokens_config, end_time)
        else:
            print(f"Current UTC time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
            time.sleep(1)

if __name__ == "__main__":
    INTERVAL = 1
    
    TOKEN1 = 'OIK'
    TOKEN1_MIN_BAL = 1
    
    TOKEN2 = 'PELL'
    TOKEN2_MIN_BAL = 1
    
    tokens_config = {
        TOKEN1: {
            'BAL_MIN': TOKEN1_MIN_BAL,
            'TRADING_PAIR': f'{TOKEN1}/USDT'
        },
        TOKEN2: {  # 2つ目のトークンの例
            'BAL_MIN': TOKEN2_MIN_BAL,
            'TRADING_PAIR': f'{TOKEN2}/USDT'
        }
    }

    main(tokens_config)