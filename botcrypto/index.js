const crypto = require("crypto");
const axios = require("axios");

const SYMBOL = "DOGEUSDT";
const QUANTITY = 9;
const API_KEY = "";
const SECRET_KEY = "";
const API_URL = "https://testnet.binance.vision";

let isOpened = false;

function calcSMA(data) {
  const closes = data.map(candle => parseFloat(candle[4]));
  const sum = closes.reduce((a, b) => a + b, 0);
  return sum / data.length;
}

async function fetchCandles() {
  const { data } = await axios.get(`${API_URL}/api/v3/klines?limit=21&interval=1m&symbol=${SYMBOL}`);
  return data;
}

async function start() {
  try {
    const data = await fetchCandles();
    const candle = data[data.length - 1];
    const price = parseFloat(candle[4]);

    console.clear();
    console.log(SYMBOL);
    console.log("Price: " + price);

    const sma21 = calcSMA(data);
    const sma13 = calcSMA(data.slice(8));
    console.log("SMA13: " + sma13);
    console.log("SMA21: " + sma21);
    console.log("Is Opened? " + isOpened);

    if (sma13 > sma21 && !isOpened) {
      isOpened = true;
      await newOrder(SYMBOL, QUANTITY, "BUY");
    } else if (sma13 < sma21 && isOpened) {
      isOpened = false;
      await newOrder(SYMBOL, QUANTITY, "SELL");
    } else {
      console.log("Aguardar");
    }
  } catch (err) {
    console.error("Erro no loop principal:", err);
  }
}

async function newOrder(symbol, quantity, side) {
  const order = {
    symbol,
    side,
    type: "MARKET",
    quantity,
    timestamp: Date.now()
  };

  const signature = crypto
    .createHmac("sha256", SECRET_KEY)
    .update(new URLSearchParams(order).toString())
    .digest("hex");

  const signedOrder = { ...order, signature };

  try {
    const { data } = await axios.post(
      `${API_URL}/api/v3/order`,
      new URLSearchParams(signedOrder).toString(),
      { headers: { "X-MBX-APIKEY": API_KEY } }
    );

    console.log("Ordem executada:", data);
  } catch (err) {
    console.error("Erro ao executar ordem:", err.response?.data || err.message);
  }
}

setInterval(start, 1000); // Usar 1 minuto para candles de 1m

start();