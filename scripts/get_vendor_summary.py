import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy import text
import logging 


logging.basicConfig(filename="logs/get_vendor_summary.log",
                   level=logging.DEBUG,
                   format="(asctime)s- %(levelname)s-%(message)s",
                   filemode="a")



def create_vendor_summary(engine):
    vendor_sales_summary=pd.read_sql_query("""WITH FreightSummary AS(
     SELECT VendorNumber,SUM(Freight) AS FreightCost
     FROM vendor_invoice 
     GROUP BY VendorNumber),

    PurchaseSummary AS (
     SELECT
     p.VendorNumber,
     p.VendorName,
     p.Brand,
     p.Description,
     p.PurchasePrice,
     pp.Volume,
     pp.Price AS ActualPrice,
     SUM(p.Quantity) as TotalPurchaseQuantity,
     SUM(p.Dollars) as TotalPurchaseDollars
     FROM purchases p
     JOIN purchase_prices pp 
     ON p.Brand= pp.Brand
     WHERE p.PurchasePrice > 0
     GROUP BY p.VendorNumber, p.VendorName, p.Brand,p.Description, p.PurchasePrice,             pp.Volume, pp.Price),
  

    SalesSummary AS( 
     SELECT 
     VendorNo,
     Brand,
     SUM(SalesDollars) as TotalSalesDollars,
     SUM(SalesPrice) as TotalSalesPrice,
     SUM(SalesQuantity) as TotalSalesQuantity,
     SUM(ExciseTax) as TotalExciseTax
     From sales
     GROUP BY VendorNo, Brand)
 


     SELECT 
        ps.VendorNumber,
        ps.VendorName,
        ps.Brand,
        ps.Description,
        ps.PurchasePrice,
        ps.Volume,
        ps.ActualPrice,
        ps.TotalPurchaseQuantity,
        ps.TotalPurchaseDollars,
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalSalesQuantity,
        ss.TotalExciseTax,
        fs.FreightCost
     FROM PurchaseSummary ps
     LEFT JOIN SalesSummary ss
        ON ps.VendorNumber= ss.VendorNo
        AND ps.Brand=ss.Brand
     LEFT JOIN FreightSummary fs
        ON ps.VendorNumber= fs.VendorNumber
     ORDER BY ps.TotalPurchaseDollars DESC""",engine)

     return vendor_sales_summary


def clean_data(df):
    
    df['Volume']=df['Volume'].astype('float')
    df.fillna(0,inplace=True)
    
    df['VendorName']= df['VendorName'].str.strip()
    df['Description']= df['Description'].str.strip()

    df['GrossProfit'] = df['TotalSalesDollars']-df['TotalPurchaseDollars']
    df['ProfitMargin']=np.where(df['TotalSalesDollars']==0,0,df['GrossProfit']/ df['TotalSalesDollars'])*100
    df['StockTurnover'] =np.where(df['TotalPurchaseQuantity']==0,0, df['TotalSalesQuantity']/df['TotalPurchaseQuantity'])
    df['SalesToPurchaseRatio']=np.where(df['TotalPurchaseDollars']==0,0,  df['TotalSalesDollars']/df['TotalPurchaseDollars'])
    df.replace([np.inf,-np.inf], np.nan, inplace=True)

    return df
def ingest_db(df,table_name,engine):
    '''this function will ingest the dataframe into database table'''
    df.to_sql(table_name, con=engine, if_exists='replace', index =False,chunksize=1000)


if __name__=='__main__':
    server = r'LAPTOP-OKI5QJM1\SQLEXPRESS'   
    database='Inventory'

    engine=create_engine(f"mssql+pyodbc://@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

    logging.info('Creating Vendor Summary Table.....')
    summary_df= create_vendor_summary(engine)
    logging.info(summary_df.head())

    logging.info('Cleaning Data....')
    clean_df=clean_data(summary_df)
    logging.info(clean_df.head())

    logging.info('Ingestion data....')
    ingest_db(clean_df,'vendor_sales_summary',engine)
    logging.info('Completed')
    


















    

