import {createRouter, createWebHistory} from "vue-router";


// 创建路由对象
const router = createRouter({
    history: createWebHistory(),
    // 配置路由的数组
    routes: [
        {
            path: '/',  // 访问路径
            component: () => import('../components/Login.vue'), // 组件
        },
        {
            path: '/chat',
            component: () => import('../components/Chat.vue'),
        }
    ],
});



// 导出路由对象
export default router;
