# Import python packages
import streamlit as st
from snowflake.snowpark.functions import col 
import requests
import pandas as pd

# Write directly to the app
st.title(f" :cup_with_straw: Customize Your Smoothie :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smothie")

# option = st.selectbox (
#     'What is your favourite fruits?',
#     ('Banana','Strawberries','Peaches','Oranges','Plums')
# )
# st.write('Your favourite fruits is:',option)
cnx= st.connection("snowflake")
session = cnx.session()
name_on_order = st.text_input('Name on Smoothie')
st.write('The name on the smoothie will be ',name_on_order)

my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'),col('SEARCH_ON'))
#st.dataframe(data= my_dataframe, use_container_width=True)
#st.stop()

#convert the snowpark dataframe into as pandas dataframe so that we can use the loc function
pd_df = my_dataframe.to_pandas()
# st.dataframe(pd_df)
# st.stop()

ingredients_list = st.multiselect('Choose upto 5 incredients', my_dataframe, max_selections=5)
# st.selectbox('choose fruit', my_dataframe)

if(ingredients_list):
    #st.write(ingredients_list)
    st.text(ingredients_list)

    ingredients_string= ''
    for each_fruit in ingredients_list:
        ingredients_string+= each_fruit+ ' '
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == each_fruit, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', each_fruit,' is ', search_on, '.')
        st.subHeader(each_fruit + ' Nutrition Information')
        smoothiefroot_response= requests.get("https://my.smoothiefroot.com/api/fruit/" +each_fruit)
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)

    # st.write(ingredients_string)

    my_insert_stmt= """ insert into smoothies.public.orders(name_on_order,ingredients
    )  values ('"""+ name_on_order + """','""" +ingredients_string + """ ')"""

    #st.write(my_insert_stmt)
  #  st.stop()
    time_to_insert= st.button('Submit Order')
    if time_to_insert:
        session.sql(my_insert_stmt).collect()

        st.success(f'✅ Your Smoothie is ordered,{ name_on_order}!')

#new section to display smoothiefroot nitrition information
#st.text(smoothiefroot_response.json())
