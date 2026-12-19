<script setup>
import { computed, ref, reactive, onUnmounted, onMounted, watch } from 'vue'
import { useImage } from 'vue-konva'
import axios from 'axios'
import testImage from '@/assets/images/test_image.webp'
import MapItem from './MapItem.vue'
import DraggableResizableVue from 'draggable-resizable-vue3'

const isLoading = ref(false);
const isGrid = ref(true);
const mapInitialized = ref(false);
const token = ref(sessionStorage.getItem("token"));
const campaignID = ref(null);

const emit = defineEmits(['contextmenu', 'move-map', 'resize-map'])
const maps = defineModel({
    type: Object,
    default: () => ({})
})

// Set to zero so it can react to the container on CampaignView.vue
const stageConfig = reactive({
    width: 0,
    height: 0,
});

const mapConfig = reactive ({
    x: 0,
    y: 0,
    width: 0,
    height: 0,
    scale: 1,
    draggable: true
});

// Static Image (will allow to be changed later)
// You can create a default welcome image like Roll20
const mapImageSrc = ref(testImage);

// Default image
const [mapImage] = useImage(mapImageSrc);

const containerRef = ref(null);

let resizeObserver = null;

// Gets map based on the campaign id
const getMap = async () => {
    campaignID.value = sessionStorage.getItem('campaignID');
    if (campaignID.value == null) {
        console.error("Unable to get map")
        // alert("Error grabbing map, try again!")
        return;
    }

    isLoading.value = true;

    try {
        const response = await axios.get(`http://localhost:8000/campaign/${campaignID.value}/get-map/`, {
            headers: { Authorization: `Bearer ${token.value}` },
            responseType: 'blob'
        });
        const blobUrl = URL.createObjectURL(response.data)
        console.log("Map info" ,response.data)
        if (mapImageSrc.value?.startsWith('blob:')) URL.revokeObjectURL(mapImageSrc.value) 
        mapImageSrc.value = blobUrl
    } catch (error) {
        console.error("Error loading map", error)
    } finally {
        isLoading.value = false;
    }
}

const handleToggleGrid = () => {
    // console.log("Grid value: ", isGrid.value)
    isGrid.value = !isGrid.value
    // console.log("Grid value after: ", isGrid.value)
}

watch(
    [mapImage, () => stageConfig.width, () => stageConfig.height],
    () => {
        if (mapImage.value && !mapInitialized.value && stageConfig.width && stageConfig.height) {
            initializeMapSize()
        }
    }
)

onMounted(() => {
    resizeObserver = new ResizeObserver((entries) => {
        const { width, height } = entries[0].contentRect
        stageConfig.width = width
        stageConfig.height = height
    })
    resizeObserver.observe(containerRef.value)
    getMap()
})

const initializeMapSize = () => {
    const imgWidth = mapImage.value?.naturalWidth || 0
    const imgHeight = mapImage.value?.naturalHeight || 0

    if (!imgWidth || !imgHeight) return

    const fitScale = Math.min(
        stageConfig.width / imgWidth,
        stageConfig.height / imgHeight
    )

    mapConfig.width = imgWidth * fitScale
    mapConfig.height = imgHeight * fitScale
    mapConfig.x = (stageConfig.width - mapConfig.width) / 2
    mapConfig.y = (stageConfig.height - mapConfig.height) / 2
    mapConfig.scale = 1

    mapInitialized.value = true
}

// Disconnects the resizeObserver
onUnmounted(() => {
    resizeObserver?.disconnect()
})

// Allow dm to change this value while in edit mode
const gridSize = 40; // Plan to allow DM to edit 

const gridLines = computed(() => {
    const lines = [];
    let id = 0;

      // Vertical lines
    for (let x = 0; x < stageConfig.width; x += gridSize) {
        lines.push({
        id: `v-${id++}`,
        config: {
            points: [x, 0, x, stageConfig.height],
            stroke: '#ddd',
            strokeWidth: 1,
        },
        });
    }

    // Horizontal lines
    for (let y = 0; y < stageConfig.height; y += gridSize) {
        lines.push({
        id: `h-${id++}`,
        config: {
            points: [0, y, stageConfig.width, y],
            stroke: '#ddd',
            strokeWidth: 1,
        },
        });
    }

    return lines;
})


function handleMapContextMenu(e, map) {
    e.preventDefault()
    emit('contextmenu', e, map)
}

const handleMapMove = (mapData) => {
    // console.log("Map data: ", mapData)
    emit('move-map', mapData)
}

defineExpose({ getMap, handleToggleGrid })
</script>

<template>
    <div ref="containerRef" class="canvas-root">
        <DraggableResizableVue
            v-for="[mapId, map] in Object.entries(maps)"
            :key="mapId"
            v-model:x="map.x"
            v-model:y="map.y"
            v-model:w="map.width"
            v-model:h="map.height"
            v-model:active="map.isActive"
            :lock-aspect-ratio="true"
            :style="{zIndex: map.z_index}"
            @resizestop="emit('resize-map', { map_id: map.map_id, width: map.width, height: map.height, x: map.x, y: map.y })"
        >
            <MapItem
                v-model="maps[mapId]"
                @contextmenu="handleMapContextMenu"
                @move-map="handleMapMove"
            />
        </DraggableResizableVue>
        <v-stage ref="stageRef" :config="stageConfig" >
            <v-layer v-if="isGrid">
                <v-line v-for="line in gridLines" :key="line.id" :config="line.config" />
            </v-layer>
        </v-stage>
    </div>
</template>

<style scoped>
.canvas-root {
    position: relative;
    width: 100%;
    height: 100%;
    background-color: #5b8bb6;
}

:deep(.konvajs-content) {
    position: absolute !important;
    inset: 0;
    z-index: 999;
    pointer-events: none;
}
</style>