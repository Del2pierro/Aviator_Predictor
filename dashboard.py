import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time


from Modules.dataset import Dataset
from Modules.train_predict import Predictor


class Dashboard:
    def __init__(self):
        self.dataset = Dataset()
        self.predictor = Predictor()

    def run(self):
        st.title("Aviator Prediction Dashboard")
        st.write("Real-time monitoring and prediction for Aviator game.")

        try:
            # Display latest data
            data = self.dataset.get_data()
            if not data.empty:
                st.subheader("Latest Multiplier")
                latest = data.iloc[-1]
                st.write(f"Timestamp: {latest['timestamp']}, Multiplier: {latest['multiplier']}")

                # Prediction
                pred = self.predictor.predict_next(data)
                st.subheader("Next Multiplier Prediction")
                st.write(f"Predicted: {pred['prediction']:.2f}")
                st.write(f"Confidence Interval: ({pred['confidence_interval'][0]:.2f}, {pred['confidence_interval'][1]:.2f})")

                # Plot
                st.subheader("Multiplier History")
                fig, ax = plt.subplots()
                ax.plot(data['timestamp'], data['multiplier'])
                ax.set_xlabel('Time')
                ax.set_ylabel('Multiplier')
                st.pyplot(fig)
            else:
                st.write("No data available.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

        # Auto refresh
            time.sleep(1)
            st.rerun()


if __name__ == "__main__":
    dashboard = Dashboard()
    dashboard.run()