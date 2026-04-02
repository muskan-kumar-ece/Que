import { Router, type IRouter } from "express";
import healthRouter from "./health";
import quebetRouter from "./quebet";

const router: IRouter = Router();

router.use(healthRouter);
router.use("/quebet", quebetRouter);

export default router;
