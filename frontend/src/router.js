import {createBrowserRouter, Navigate } from "react-router-dom";
import {LoginPage} from "./pages/LoginPage";
import {MainLayout} from "./layouts/MainLayout";
import {PizzasPage} from "./pages/PizzasPage";
import {Chat} from "./components/Chat";

const router = createBrowserRouter([
    {
        path:'', element:<MainLayout/>, children:[
            {
                index:true, element:<Navigate to={'login'}/>
            },
            {
                path:'login', element: <LoginPage/>
            },
            {
                path: 'pizzas', element: <PizzasPage/>
            },
            {
                path:'chat', element: <Chat/>
            }
        ]
    }
])

export {
    router
}