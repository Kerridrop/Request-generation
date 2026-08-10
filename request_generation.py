PARTNER_ID = '100000'   # партнёрский аккаунт для тестовых выборок

# Словарь маппинга названий параметров
PARAMETER_MAPPING = {
    'tourDate': 'tour_date',
    'tourId': 'tour_ids',
    'tour[]': 'tour_ids',
    'tourId[]':'tour_ids',
    'tour_list': 'tour_ids',
    'hotelGroupId': 'hotel_group_ids',
    'hotelGroupId[]': 'hotel_group_ids',
    'hotelGroups[0][id]':'hotel_group_ids',
    'hotelGroups[1][id]':'hotel_group_ids',
    'hotelGroups[2][id]':'hotel_group_ids',
    'hotelGroups[3][id]':'hotel_group_ids',
    'hotelGroups[4][id]':'hotel_group_ids',
    'hotelGroups[5][id]':'hotel_group_ids',
    'hotelGroups[6][id]':'hotel_group_ids',
    'hotelGroups[7][id]':'hotel_group_ids',
    'hotelGroups[8][id]':'hotel_group_ids',
    'hotel_list': 'hotel_group_ids',
    'classId': 'class_id',
    'class[]': 'class_id',
    'isBack': 'is_back',
    'return_type': 'is_back',
    'departureCityId': 'departure_city_id',
    'departure_city': 'departure_city_id',
    'arrivalCityId': 'arrival_city_id',
    'arrival_city': 'arrival_city_id',
    'supplierId': 'supplier_ids',
    'supplierId[]': 'supplier_ids',
    'flightId[]': 'flight_id',
    'flight': 'flight_id',
    'dateBeg':'datebeg',
    'dateEnd':'dateend',
    'departureDate':'datebeg',
    'arrivalDate':'dateend',
    'stateFrom':'departure_city_id',
    'stateTo':'arrival_city_id'
}

def parse_tour_data(file_path):
    """Читает payload из файла и приводит имена параметров к единому виду."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        

        line_iterator = iter(lines)
        
        data = {
            'tour_date': None,
            'tour_ids': [],
            'hotel_group_ids': [],
            'supplier_ids': [],
            'class_id': None,
            'is_back': None,
            'departure_city_id': None,
            'arrival_city_id': None,
            'supplier_id': None,
            'flight_id': [],
            'datebeg':None,
            'dateend':None
        }
        
        for line in line_iterator:
            line = line.strip()
            if not line:
                continue
                
            mapped_key = PARAMETER_MAPPING.get(line)
            
            if mapped_key:
                value = next(line_iterator).strip()
                
                if mapped_key in ['tour_ids', 'hotel_group_ids', 'supplier_ids','flight_id']:
                    if value:
                        data[mapped_key].append(value)
                else:
                    data[mapped_key] = value
        
        data['tour_ids'] = ','.join(data['tour_ids'])
        data['flight_id'] = ','.join(data['flight_id'])
        data['hotel_group_ids'] = ','.join(data['hotel_group_ids'])
        data['supplier_ids'] = ','.join(data['supplier_ids'])
        
        
        # Отладочный вывод
        print("\nСобранные параметры:")
        print(f"Дата тура: {data['tour_date']}")
        print(f"Дата вылета:{data['datebeg']}")
        print(f"Дата прилета:{data['dateend']}")
        print(f"Туры: {data['tour_ids']}")
        print(f"Отельные группы: {data['hotel_group_ids']}")
        print(f"Поставщики: {data['supplier_ids']}")
        print(f"Класс: {data['class_id']}")
        print(f"Обратный: {data['is_back']}")
        print(f"Город отправления: {data['departure_city_id']}")
        print(f"Город прибытия: {data['arrival_city_id']}")
        print(f"Рейс: {data['flight_id']}")
        
        return data
    
    except FileNotFoundError:
        print(f"Ошибка: файл {file_path} не найден")
        return None
    except Exception as e:
        print(f"Произошла ошибка при чтении файла: {str(e)}")
        return None
    
def generate_sql_query(data, query_type):
    """Собирает вызов хранимой процедуры из разобранных данных."""
    if query_type == 1:
        return (
            f"exec dbo.usp_GetSaleTours\n"
            f"@Fdate = '{data['tour_date']}',\n"
            f"@Ldate = '{data['tour_date']}',\n"
            f"@tour = '{data['tour_ids']}',\n"
            f"@isback = '{data['is_back']}',\n"
            f"@class = {data['class_id']},\n"
            f"@hotel_group_id = '{data['hotel_group_ids']}'"
        )
    
    elif query_type == 2:
        return (
            f"exec dbo.usp_GetFlightSalesDynamics\n"
            f"@datebeg='{data['datebeg']} 00:00:00',\n"
            f"@dateend='{data['dateend']} 00:00:00',\n"
            f"@partner='{PARTNER_ID}',\n"
            f"@tourCSV='{data['tour_ids']}',\n"
            f"@classCSV='{data['class_id']}',\n"
            f"@ptypeCSV='14',\n"
            f"@claimType='1'"
        )
    
    elif query_type == 3:
        return (
            f"exec dbo.usp_GetPricesAndBlocks\n"
            f"@DateBeg = '{data['datebeg']}',\n"
            f"@DateEnd = '{data['dateend']}',\n"
            f"@tour_id = '{data['tour_ids']}',\n"
            f"@DepartureCity_id = '{data['departure_city_id']}',\n"
            f"@ArrivalCity_id = '{data['arrival_city_id']}',\n"
            f"@Supplier_id = '{data['supplier_ids']}',\n"
            f"@Flight_id = '{data['flight_id']}',\n"
            f"@Class_id = {data['class_id']},\n"
            f"@Tariff_id = 14,\n"
            f"@Fare_id = 1,\n"
            f"@StayDays = '2,3,4,5,6,7,8,9,10,11,12,13,14'"
        )
    else:
        return "Неверный тип запроса"

def main():
    """Читает файл, спрашивает тип запроса, печатает готовый SQL."""
    file_path = 'data.txt'  #Действительный путь к файлу
    

    data = parse_tour_data(file_path)
    
    if data:
        print("\nВыберите тип SQL запроса:")
        print("1. usp_GetSaleTours")
        print("2. usp_GetFlightSalesDynamics")
        print("3. usp_GetPricesAndBlocks")
        
        try:
            query_type = int(input("Введите номер запроса (1-3): "))
            
            if 1 <= query_type <= 3:
                sql_query = generate_sql_query(data, query_type)
                print("\nСформированный SQL запрос:")
                print(sql_query)
            else:
                print("Ошибка: неверный номер запроса")
                
        except ValueError:
            print("Ошибка: введите число от 1 до 3")
    else:
        print("Ошибка: не удалось прочитать данные из файла")

if __name__ == "__main__":
    main()