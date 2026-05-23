import pandas as pd
from pathlib import Path

def load_and_process_data (file_path:str) ->pd.DataFrame:
    """load raw ames housinng data,handle structural indexing,clean mixin value using robust
    statistical mesures ,and return a processed df
    """
    
    #Open the csv file with panda using safe Path  resolution
    path = Path(file_path)
    df = pd.read_csv(path,encoding="utf-8")


    #1) remove panda id column to use official id column
    df=df.set_index("Id")


    #2) handle missing numerical values
    #using median instead of mean beacuse real estate is highly skewed by extreme luxury properties
    lot_frontage_median = df["LotFrontage"].median()
    df["LotFrontage"] =  df["LotFrontage"].fillna(lot_frontage_median)

    #3 handle missing categorical value
    # imputing with most common value (mode)and extracting index [0]
    mas_mode = df["MasVnrType"].mode()[0]
    df["MasVnrType"] = df["MasVnrType"].fillna(mas_mode)

    return df
def analyze_quality_and_garage(df: pd.DataFrame) -> pd.DataFrame:
    """
        build a multi dimensional pivot table to analyze the interaction effect bettween overall quality and garage on sale price.
    """
    
    pivot = df.pivot_table(
        index="OverallQual",
        columns="GarageCars",
        values="SalePrice",
        aggfunc="mean"
    )
    
    return pivot 


def generate_neighborhood_report (df:pd.DataFrame) -> pd.DataFrame:
    """
    Perform a split-apply-combine operation to build a geographic summary table 
    """
    
    # 4 Aggregate data by neighborhood using targeted metrics
    # Using 'MSSubClass' for volume counting as it is verified to have 0 null values we can use another but it should contains no NAN value,df.info() can help
    neighborhood_report = df.groupby('Neighborhood').agg({
    'SalePrice': 'mean',       
    'GrLivArea': 'median',    
    'MSSubClass': 'count'      
    }).reset_index()

    #Clean up column mappings for business-ready readouts
    neighborhood_report.columns = ['Neighborhood', 'Mean_Price', 'Median_Area', 'Sales_Volume']

    return neighborhood_report
    
if __name__ == "__main__":
    print("---Starting Real Estate Analytic Pipeline---")
    
    #1 Excute cleaning pipeline
    file_path = "data/train.csv"
    cleaned_df = load_and_process_data(file_path)
    print("✔️ Data succeffuly loaded ,indexed and missing values imputed")
    
    #2 matrix analysis pivot
    price_matrix = analyze_quality_and_garage(cleaned_df)
    print("\n--- Sale Price Matrix (Quality vs Garage Saets) ---")
    print(price_matrix)
    
    #3 geographic Audit (goupBy + Agg)
    geo_repport = generate_neighborhood_report(cleaned_df)
    print("\n--- Geophraphic Market report top(5) rows ---")
    print(geo_repport.head())





    