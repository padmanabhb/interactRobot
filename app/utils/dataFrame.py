import pandas as pd
import sys
import os
from typing import Optional
from app.utils.logger import (
    log_general_info
)

class GetDataFromCSV:

    dataLocation: str = "C:/Users/pabandi/OneDrive - Discount Tire/Padmanabh/Vision/Robotic Arm/interactRobot/app/data"
    _df: pd.DataFrame = pd.DataFrame()

    

    @classmethod
    def getDataFromCSV(cls, fileName: str) -> None:
        path = os.path.join(cls.dataLocation, fileName)
        df = pd.read_csv(
            path,
            sep=",",
            quotechar='"'
        )
        cls._df = df

    @classmethod
    def getSlotForCard(cls, card: str) -> Optional[str]:
        cls._df.empty       
        cls.getDataFromCSV("cardToSlot-mapping.csv")
        matches = cls._df.loc[cls._df["card"] == card.strip().lower(), "slot"]
        # print(f"Found slot "+ cardSlot + "for card "+ card")
        return str(matches.iat[0])
    
    @classmethod
    def getCardSlotPositions(cls, slot: str) -> pd.DataFrame:
        cls._df.empty
        cls.getDataFromCSV("slotPosition-mapping.csv") 
        filtered_df = cls._df.loc[cls._df['slot'].astype(str) == slot,['position', 'waypoint']]
        return filtered_df 
    
    @classmethod
    def getPED(cls, store: str, env: str) -> str:
        cls._df.empty       
        cls.getDataFromCSV("storeToPED-mapping.csv")    
        mask = (cls._df["store"].astype(str) == store) & \
                (cls._df["env"] == env)
        matches = cls._df.loc[mask, "pedposition"]
        return str(matches.iloc[0])

    @classmethod
    def getPEDPosition(cls, ped: str) -> pd.DataFrame:
        cls._df.empty
        cls.getDataFromCSV("pedPosition-mapping.csv") 
        filtered_df = cls._df.loc[cls._df['ped'].astype(str) == ped,['position', 'waypoint']]
        # print(f"Found positions for ped {ped}: subset=\n{filtered_df}")
        return filtered_df 







    
