workspace "Gym Class Booking" "Запис на групові тренування" {
    model {
        member = person "Member" "Учасник тренувань"
        coach = person "Coach" "Тренер заняття"
        gym = softwareSystem "Gym Class Booking" "Веде розклад, записи та відвідування" {
            web = container "Web App" "Показує розклад і приймає дії користувачів" "HTML, JavaScript" "Browser"
            api = container "Booking API" "Перевіряє правила і підтверджує записи" "Python, Flask"
            db = container "Database" "Зберігає заняття, учасників та їхні записи" "SQLite" "Database"
        }
        mail = softwareSystem "EmailService" "Зовнішня служба електронної пошти" "External"

        member -> gym "Обирає заняття і керує власними записами"
        coach -> gym "Публікує заняття й відмічає відвідування"
        gym -> mail "Передає підтвердження для надсилання"
        member -> web "Обирає заняття і керує власними записами"
        coach -> web "Публікує заняття й відмічає відвідування"
        web -> api "Надсилає запити та отримує результат" "JSON/HTTPS"
        api -> db "Перевіряє місця і зберігає записи" "SQL, sqlite3"
        api -> mail "Передає підтвердження після фіксації запису" "HTTPS"
    }
    views {
        systemContext gym "context" {
            include *
            autolayout tb
        }
        container gym "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
