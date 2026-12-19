import { createApp } from 'vue'
import VueKonva from 'vue-konva'
import App from './App.vue'
import './assets/style.css'
import { createWebHistory, createRouter } from 'vue-router'
import HomeView from './view/HomeView.vue'
import LoginView from './view/LoginView.vue'
import RegisterView from './view/RegisterView.vue'
import CampaignDashboardView from './view/CampaignDashboardView.vue'
import CampaignView from './view/CampaignView.vue'
import CharacterManagerView from './view/CharacterManagerView.vue'
import NPCManagerView from './view/NPCManagerView.vue'


const routes = [
  {
    path: "/",
    name: "home",
    component: HomeView
  },
  {
    path: "/login",
    name: "login",
    component: LoginView
  },
  {
    path: "/register",
    name: "register",
    component: RegisterView
  },
  {
    path: "/campaign-dashboard",
    name: "campaign-dashboard",
    component: CampaignDashboardView
  },
  {
    path: "/campaign/:campaign_id",
    name: "campaign",
    component: CampaignView
  },
  {
    path: "/characters",
    name: "characters",
    component: CharacterManagerView
  },
  {
    path: "/npc",
    name: "npc",
    component: NPCManagerView
  }
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
})

createApp(App)
.use(router)
.use(VueKonva)
.mount('#app')