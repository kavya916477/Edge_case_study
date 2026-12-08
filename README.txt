23CIT73 - AI EDGE COMPUTING - MODULE V
Three Healthcare Case Study Teaching Simulation
For Windows 10

IMPORTANT:
This is an educational simulation using virtual readings. It is NOT a medical device
and must not be used for diagnosis or patient-care decisions.

FILES:
train.py          Trains the logistic-regression model used by Case Study II.
test_labs.py      Runs basic checks.
edge_server.py    Receives device readings, performs edge analysis and publishes
                  encrypted summaries.
cloud.py          Receives encrypted summaries (does not decrypt them).
simulate.py       Simulates the pulse oximeter, BP monitor and body composition scale.
crypto_utils.py   AES-GCM encryption helpers.
requirements.txt  Python packages.

WINDOWS 10 SETUP:
1. Install Python 3.10 or later from https://www.python.org/downloads/
   During installation, tick "Add Python to PATH".
2. Extract this ZIP file.
3. Open the extracted edge_labs folder.
4. Click the File Explorer address bar, type cmd, and press Enter.
5. In Command Prompt run:
      py -m venv .venv
      .venv\Scripts\activate
      python -m pip install --upgrade pip
      pip install -r requirements.txt
      python train.py
      python test_labs.py

RUN THE DEMO (FOUR COMMAND PROMPT WINDOWS):
In EACH new Command Prompt, go to the edge_labs folder and activate:
      .venv\Scripts\activate

Window 1 - MQTT broker:
      amqtt
Keep this window open. If the command is not found, try:
      python -m amqtt

Window 2 - Edge server:
      python edge_server.py

Window 3 - Cloud receiver:
      python cloud.py

Window 4 - Run ONE virtual device at a time:
      python simulate.py oximeter
      python simulate.py bp
      python simulate.py scale

Stop each simulator with Ctrl+C. Restart edge_server.py between case studies
if you want a clean set of readings.

WHAT TO SHOW IN THE VIDEO:
- Show your name and USN in a Notepad file or on the report cover.
- Show the edge server running.
- Run each of the three simulator commands and show the edge alerts.
- Briefly show the cloud receiver receiving encrypted summaries.
- Do not show only slides; record the actual terminal execution.

CASE STUDY LOGIC:
I. Oximeter: S/F ratio = SpO2 / FiO2 (FiO2 is represented as a fraction).
   Poor signal readings are filtered. Median of the latest 30 good readings is used.
   Teaching categories: mild >235 to 315; moderate >148 to 235; severe <=148.
   The screening logic is applied when SpO2 <=97%.

II. Blood pressure: MAP = (SBP + 2*DBP)/3.
    Logistic regression uses features from the recent 10 MAP readings.
    Output is STABLE, RISK_NEXT_5_MIN, or HYPOTENSION_NOW (MAP <65).

III. Heat index: uses the US National Weather Service heat-index approximation.
     Categories in Fahrenheit: caution >=80, extreme caution >=90,
     danger >=103, extreme danger >=125.
     Personal teaching rule raises one category if weight loss >=2%,
     body water <50%, or BMI >=30.

LIMITATIONS:
- All device data are synthetic.
- The model is trained on generated teaching data, not clinical data.
- Thresholds and personal risk rules are educational assumptions.
- One laptop is not a true secure multi-party deployment; keys and services
  are on the same machine.
