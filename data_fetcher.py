import akshare as ak
import pandas as pd

class StockData:
    def __init__(self, symbol, period='1y', market='us'):
        self.symbol = symbol.upper()
        self.period = period
        self.market = market  # 'us' 美股，'cn' A股
        self.data = None

    def fetch_data(self):
        print(f"正在获取 {self.symbol} 的数据...")
        today = pd.Timestamp.today()
        if self.period == '1y':
            start = (today - pd.DateOffset(years=1)).strftime('%Y%m%d')
        elif self.period == '6mo':
            start = (today - pd.DateOffset(months=6)).strftime('%Y%m%d')
        else:
            start = (today - pd.DateOffset(months=1)).strftime('%Y%m%d')
        end = today.strftime('%Y%m%d')

        try:
            if self.market == 'us':
                # 美股
                df = ak.stock_us_hist(
                    symbol=self.symbol,
                    period='daily',
                    start_date=start,
                    end_date=end,
                    adjust="qfq"
                )
                # 列名统一
                df = df.rename(columns={
                    '日期': 'Date',
                    '开盘': 'Open',
                    '收盘': 'Close',
                    '最高': 'High',
                    '最低': 'Low',
                    '成交量': 'Volume'
                })
                df['Date'] = pd.to_datetime(df['Date'])
                df = df.set_index('Date')
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

            else:
                # A股
                df = ak.stock_zh_a_hist(
                    symbol=self.symbol,
                    period='daily',
                    start_date=start,
                    end_date=end,
                    adjust="qfq"
                )
                df = df.rename(columns={
                    '日期': 'Date',
                    '开盘': 'Open',
                    '收盘': 'Close',
                    '最高': 'High',
                    '最低': 'Low',
                    '成交量': 'Volume'
                })
                df['Date'] = pd.to_datetime(df['Date'])
                df = df.set_index('Date')
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

        except Exception as e:
            print(f"❌ 下载失败: {e}")
            print("可能的原因：股票代码错误、日期范围无数据、akshare版本过旧")
            return None

        if df.empty:
            print(f"❌ 未获取到 {self.symbol} 的数据，请检查代码或日期范围")
            return None

        self.data = df.sort_index()
        print(f"✅ 成功获取 {len(self.data)} 条数据！")
        return self.data

    def get_basic_info(self):
        if self.data is None:
            self.fetch_data()
        if self.data is None or self.data.empty:
            print("无数据，无法显示信息")
            return
        print(f"\n股票代码: {self.symbol}")
        print(f"数据范围: {self.data.index[0].date()} 至 {self.data.index[-1].date()}")
        print(f"最高收盘价: ${self.data['Close'].max():.2f}")
        print(f"最低收盘价: ${self.data['Close'].min():.2f}")
        print(f"平均成交量: {self.data['Volume'].mean():.0f}")