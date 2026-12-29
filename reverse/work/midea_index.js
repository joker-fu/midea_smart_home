var ua = navigator.userAgent.toLowerCase()
let uaHarmony = window.navigator.userAgent
console.log('ua----------:', ua)
console.log('uaHarmony----------:', uaHarmony)
// mas地址
var masPath = ''
var hostname = window.location.hostname;
var isLocalhost = /localhost|127\.0\.0\.1/i.test(hostname);
// 2. 检测是否为纯 IP 访问（IPv4）
var isIp = /^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$/.test(hostname);
if (!!~window.location.href.indexOf('/test') || !!~window.location.href.indexOf('-sit') || isLocalhost || isIp) {
  masPath = 'https://mp-sit.smartmidea.net' // 测试环境
} else {
  masPath = 'https://mp-prod.smartmidea.net' // 生产环境
}
// masPath = 'https://mp-prod.smartmidea.net' // 生产环境
console.log('masPath:', masPath)
var opt_system = (function () {
  // 检测是否包含鸿蒙核心标识
  const hasHarmonyCore = /(harmonyos|ohos|openharmony)/i.test(ua);
  // 检测是否使用ArkWeb引擎（鸿蒙特有）
  const hasArkWeb = /arkweb/i.test(ua);
  // 专门检测OpenHarmony 5及以上版本
  const hasOpenHarmony5Plus = /openharmony\s+([5-9]|\d{2,})/i.test(ua);
  // 综合判断：包含鸿蒙核心标识或ArkWeb引擎或OpenHarmony 5及以上版本
  if (hasHarmonyCore && (hasArkWeb || hasOpenHarmony5Plus)) {
    return 'Harmony'
  }
  if (ua.indexOf('iphone') > -1) {
    return 'IOS'
  } else {
    return 'Android'
  }
})()
function getQueryStr() {
  var params = {};
  var qs = location.search.substr(1);
  var items = qs.length ? qs.split('&') : [];
  var item = null;
  var len = items.length;
  for (var i = 0; i < len; i++) {
    item = items[i].split('=');
    var key = decodeURIComponent(item[0]).toLowerCase();
    var value = decodeURIComponent(item[1]).toLowerCase();
    params[key] = value;
  }
  console.log('getQueryStr params: ', params)
  return params;
}
window.getQueryStr = getQueryStr
var pgfrom = window.getQueryStr().pgfrom
$(function () {
  //swiper切换效果
  (function () {
    console.log('opt_system------:', opt_system)
    console.log('isIos():')
    if (opt_system == 'Harmony') {
      $(document).ready(function () {
        setTimeout(() => {
          $('#app').css({
            'display': "flex",
          });
        }, 500)
        $('.download-btn').css({
          'display': "flex",
          'align-items': 'center',
          'justify-content': 'center'
        })
      })

    } else {
      $('#app').css({
        'display': "flex",
      });
    }
  })();
  //小美动画
  (function () {
    var $greetImg = $('.greet-img');
    var $greetingImg = $('.greeting-img');
    function greetToggle() {
      $greetingImg.show();
      $greetImg.hide();
      setTimeout(function () {
        $greetingImg.hide();
        $greetImg.show();
        setTimeout(function () {
          greetToggle();
        }, 3000);
      }, 3000);
    }
    greetToggle();
  })();
  function fetchArticleList(params, $container) {
    $.ajax({
      url: `${masPath}/mas/v5/app/proxy?alias=/api/mcsp_cc/cc-web/mcsp/content/external/article/page.do_untoken`,
      type: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      data: JSON.stringify(params),
      success: function (response) {
        if (response.code === '000000') {
          renderArticleList(response.data, $container, false);
        } else {
          console.log('接口code:', response.code);
          console.log('接口code!= 000000,使用本地数据');
          var fallback = $container.hasClass('video-grid-2col') ? FALLBACK_ARTICLES_DATA1 : FALLBACK_ARTICLES_DATA2;
          renderArticleList(fallback, $container, true);
        }
      },
      error: function (xhr, status, error) {
        console.log('接口异常:', error);
        console.log('接口异常使用本地数据');
        var fallback = $container.hasClass('video-grid-2col') ? FALLBACK_ARTICLES_DATA1 : FALLBACK_ARTICLES_DATA2;
        renderArticleList(fallback, $container, true);
      }
    });
  }

  function renderArticleList(data, $container, isFallback) {
    if (!data || !data.length) return;
    var isGrid = $container.hasClass('video-grid-2col');
    $container.empty();
    for (var i = 0; i < data.length; i++) {
      var item = data[i];
      var coverUrl = '';
      if (item.coverPictureList && item.coverPictureList.length > 0) {
        for (var j = 0; j < item.coverPictureList.length; j++) {
          if (item.coverPictureList[j].fileUrl) {
            coverUrl = item.coverPictureList[j].fileUrl.replace(/[?&]x-oss-image=[^&]*/, '');
            break;
          }
        }
      }
      var title = item.title || '';
      var subtitle = item.subtitle || '';
      var videoUrl = '';
      if (item.attachmentList && item.attachmentList.length > 0) {
        videoUrl = item.attachmentList[0].fileUrl || '';
      }
      var $videoItem = $('<div class="video-item"></div>');
      $videoItem.attr('data-video-url', videoUrl);
      $videoItem.attr('data-title', title);
      var $videoCover = $('<div class="video-cover"></div>');
      $videoCover.append($('<img>').attr({ src: coverUrl, alt: title }));
      if (!isFallback) {
        $videoCover.append($('<img class="play-icon-img">').attr({ src: './image/play.png', alt: '播放' }));
      }
      var $coverInfo = $('<div class="video-cover-info"></div>');
      if (isGrid) {
        $coverInfo.append($('<span class="cover-subtitle"></span>').text(title));
      } else {
        $coverInfo.append($('<span class="cover-title"></span>').text(title));
        $coverInfo.append($('<span class="cover-subtitle"></span>').text(subtitle));
      }
      $videoCover.append($coverInfo);
      $videoItem.append($videoCover);
      $container.append($videoItem);
    }
  }

  $(document).on('click', '.video-item', function () {
    var videoUrl = $(this).data('video-url') || '';
    if (!videoUrl) return;
    var videoTitle = $(this).data('title') || '';
    VideoModal.open(videoUrl, videoTitle);
    window.collectEvent('user_behavior_event', {
      widget_id: 'click_video',
      widget_name: '点击视频',
      module: 'H5',
      page_id: 'page_h5_download',
      page_name: '美居APP公共下载页',
      ext_info: {
        title: videoTitle
      }
    })
  });

  var gridParams = {
    headParams: {},
    pagination: {
      pageNo: 1,
      pageSize: 10,
    },
    restParams: {
      applicationId: 'APP202105250001EXT',
      channelCode: 'downloadH5Video01',
    }
  }
  fetchArticleList(gridParams, $('.section-video-grid .video-grid-2col'));

  var listParams = {
    headParams: {},
    pagination: {
      pageNo: 1,
      pageSize: 10,
    },
    restParams: {
      applicationId: 'APP202105250001EXT',
      channelCode: 'downloadH5Video02',
    }
  }
  fetchArticleList(listParams, $('.section-video-list .video-list-1col'));
  //下载
  (function () {
    var $downloadBtn = $('.download-btn');
    var $downloadBtnWx = $('.download-wx-btn');
    var $mask = $('.mask');
    var $closeBtn = $('.openBrowser');
    var $downloadHint = $('.download-hint');
    var $author = $('.author')
    if (isWeiXin()) {
      $downloadBtn.hide()
      $downloadBtnWx.show()
    } else {
      $downloadBtn.show()
      $downloadBtnWx.hide()
    }
    // var $xcxBtn = $('.center-box');
    //默认隐藏隐私协议、权限、开发者信息
    //xiaozou
    $downloadHint.hide()
    $author.hide()
    // $xcxBtn.hide() //隐藏小程序按钮
    var $_GET = (function () {
      var url = window.document.location.href.toString();
      url = url.replace("amp;", "").replace("amp;", "");
      var u = url.split("?");
      if (typeof (u[1]) == "string") {
        u = u[1].split("&");
        var get = {};
        for (var i in u) {
          var j = u[i].split("=");
          get[j[0]] = j[1];
        }
        return get;
      } else {
        return {};
      }
    })();
    var random_number = Math.floor(Math.random() * 10000000);

    burialPoint('URL')

    window.collectEvent('user_page_view', {
      page_path: window.location.href,
      page_title: '美的美居',
      module: '公共',
      page_type: 'H5',
      page_id: 'page_h5_download_meiju',
      page_name: '美的美居H5公共下载页',
      page_path: window.location.href,
      object_type: "pgfrom",
      object_id: from,
      ext_info: {}
    })
    // 获取安卓下载链接
    function getAndroidLink(callback) {
      $.ajax({
        url: `${masPath}/mas/v5/app/proxy?alias=/meiju-web/v1/apisix/gray/app/getUpgradeStrategy`,
        type: "POST",
        headers: {
          "Content-Type": "application/json" // 设置请求头的Content-Type为application/json
        },
        data: JSON.stringify({
          os: "Android",
          iotAppId: "900",
          sourceType: "H5"
        }), // 请求参数
        success: function (response) {
          console.log('获取安卓下载链接', response)
          if (response.code === 0) {
            androindLink = response.data.packUrl
            callback && callback()
          } else {
            alert('下载失败，请前往应用商店搜索“美的美居”进行下载')
          }
        },
        error: function (xhr, status, error) {
          alert('下载失败，请前往应用商店搜索“美的美居”进行下载')
          console.log(error); // 失败回调函数，处理错误信息
        }
      });
    }

    // var androindLink="http://mjfile.smartmidea.net/android/meiju_4.1.0.apk";//动态页面生成替换
    var androindLink = "";//从后台获取下载地址
    var iosLink = "https://itunes.apple.com/us/app/mei-ju/id948600146";//动态页面生成替换
    var wechatLink = "http://a.app.qq.com/o/simple.jsp?pkgname=com.midea.ai.appliances";//固定的引用宝链接
    console.log('7.5.0_2021041901')
    console.log($_GET)
    if (opt_system != 'Harmony') {
      getAndroidLink()
    }

    var url = location.search;
    var from = ''
    var targetUrl = ''
    var env = 'prod'
    if (window.location.href.indexOf('/test') > -1 || window.location.href.indexOf('-sit') > -1) {
      env = 'sit'
    }
    console.log(url)
    if (url.indexOf("?") != -1) {
      var arr = url.substr(1).split("&");
      console.log(arr)
      var o = {};
      for (var i = 0; i < arr.length; i++) {
        var newarr = arr[i].split("=");
        o[newarr[0]] = newarr[1];
      }
      console.log(o)

      if (o.hasOwnProperty("pgfrom")) {
        from = decodeURIComponent(o.pgfrom).toLowerCase();
      }
      console.log(from)
      if (o.hasOwnProperty("targetUrl")) {
        targetUrl = decodeURIComponent(o.targetUrl);
      }
      console.log(targetUrl)
    }
    window.collectEvent('init', {
      app_id: 10000011,//必须替换成申请的 app_id  测试是10000010  生产10000011
      channel_domain: 'https://iotsdk.midea.com',  // 替换为私有部署部署服务地址
      // channel: 'cn',
      log: true, // 开启调试日志
      disable_sdk_monitor: true,
      disable_session: true,
    });
    window.collectEvent('start')
    //这里的事件、属性只是示例，请结合自己的需求进行自定义埋点。
    window.collectEvent('user_page_view', {
      page_path: window.location.href,
      page_title: '美的美居',
      module: '公共',
      page_type: 'H5',
      page_id: 'page_h5_download_meiju',
      page_name: '美的美居H5通用下载页',
      page_path: window.location.href,
      object_type: "pgfrom",
      object_id: from
    })
    console.log('targetUrl: ', targetUrl)
    console.log('opt_system: ', opt_system)
    console.log('isIos: ', isIos())
    console.log('pgfrom: ', pgfrom)
    // 非微信环境隐藏
    if (!isWeiXin()) {
      if (targetUrl && opt_system != 'Harmony') { // 来源是短链接并带有targetUrl，则自动打开app，并打开链接中带的url页面
        if (isIos()) { // ios替换成unversal link
          if (env == 'prod') { // 区分测试环境跟生产环境
            targetUrl = targetUrl.replace('midea-meiju://com.midea.meiju/main', 'https://i.msmartlife.com/share');
            targetUrl = targetUrl.replace('meiju://com.midea.meiju/main', 'https://i.msmartlife.com/share');
          } else {
            targetUrl = targetUrl.replace('midea-meiju://com.midea.meiju/main', 'https://i-sit.msmartlife.com/share');
            targetUrl = targetUrl.replace('meiju://com.midea.meiju/main', 'https://i-sit.msmartlife.com/share');
          }
        }
        window.location.href = targetUrl
      } else {
        if (isAndroid()) {
          setTimeout(() => {
            const iframe = document.createElement('iframe')
            iframe.style.display = 'none'
            iframe.src = 'midea-meiju://com.midea.meiju/main'
            document.body.appendChild(iframe);
          }, 100)
        } else if (isIos() && (!pgfrom || pgfrom !== 'qwen')) {
          console.log('ios 跳转: ', pgfrom)
          window.location.href = iosLink
        }
      }
    } else {
      // $xcxBtn.attr("style","display:block;")
      // $xcxBtn.show() 
      let params = {
        "appKey": 'wxf2b58fbf82f43b59',
        "url": location.href.split('#')[0]
      }
      console.log('微信获取签名参数', params)
      $.ajax({
        type: "POST",
        url: "https://weixin.midea.com/wcp/sic/api/WCP_MP_MAKE_SIGNATURE/9c393d3d60da4f30af02d9da05b53dea/40adecda-f38b-402f-9d0e-de914c77b67c",
        data: params,
        headers: {
          "Content-type": 'application/x-www-form-urlencoded '
        },
        dataType: "json",
        success: function (data) {
          console.log('获取签名 data', data)
          // alert(JSON.stringify(location.href.split('#')[0]))
          if (data) {
            wx.config({
              debug: false, // 调试时可开启   
              appId: data.data.appid, // 
              timestamp: data.data.timestamp.toString(), // 必填，填任意数字即可
              nonceStr: data.data.noncestr, // 必填，填任意非空字符串即可
              signature: data.data.signature, // 必填，填任意非空字符串即可
              jsApiList: ['chooseImage'], // 必填，随意一个接口即可 
              openTagList: ['wx-open-launch-app'], // 填入打开小程序的开放标签名
            })
            wx.ready(function () {
              console.log('wx ready')
            })
            wx.error(function (error) {
              console.log('wx error', error)
            })
            var btn = document.getElementById('launch-btn');
            btn.addEventListener('ready', function (e) {
              console.log('success');
            });
            btn.addEventListener('launch', function (e) {
              console.log('点击了立即打开 launch: ', e)
              window.collectEvent('user_behavior_event', {
                widget_id: 'click_btn_btnAppopenApp',
                widget_name: '立即打开',
                page_path: window.location.href,
                module: '公共',
                page_id: 'page_h5_download_meiju',
                page_name: '美的美居H5公共下载页',
                page_module: '',
                rank: '',
                object_type: "pgfrom",
                object_id: from,
                ext_info: {
                  page_path: window.location.href
                }
              })
            });
            btn.addEventListener('error', function (e) {
              console.log('fail', e.detail);
              // 前往下载页
              if (isAndroid()) {
                window.location.href = wechatLink
              } else if (isIos()) {
                window.location.href = iosLink
              }
            });
          }
        }
      });
    }

    function burialPoint(pattern) {
      var msgJson = {
        "create_time": +new Date(),
        "channel": $_GET["pgfrom"] || "",
        "opt_system": opt_system,
        "pattern": pattern
      }
      var burialData = {
        "topic": "app_burial_point",
        "msgJson": JSON.stringify(msgJson)
      }
      var urlProtocal = window.location.protocol
      var env = 'prod'
      if (window.location.href.indexOf('/test') > -1 || window.location.href.indexOf('-sit') > -1) {
        {
          env = 'sit'
          // env = 'uat'
        }
      }
      $.ajax({
        url: urlProtocal + '//mp-' + env + '.smartmidea.net/mop/v5/app/actions/sendmsgCustom',
        type: 'POST',
        dataType: 'json',
        data: burialData
      })
      // burial_Point();

    }
    /**
     * zhouhg1 create by 2019-10-30
     */

    // function burial_Point() {
    //     var msgJson = {
    //         "createTime": +new Date(),
    //         "action": "page_id_Application_"+$_GET["channelId"]+"_download" || "",
    //         "pageName": 'Application',
    //         "markKey": 'Application',
    // 		"actionResult":''
    //     }
    //     var burialData = {
    //         "topic": "app_operate_point",
    //         "msgJson": JSON.stringify(msgJson)
    //     }
    //     var urlProtocal = window.location.protocol
    //     let env = 'prod';
    //     if (window.location.href.indexOf('test') > -1 || window.location.href.indexOf('sit') > -1) {
    //     	env = 'uat'
    //     }
    //     $.ajax({
    //         url: urlProtocal + '//mp-'+ env +'.smartmidea.net/mop/v5/app/actions/sendmsgCustom',
    //         type: 'POST',
    //         dataType: 'json',
    //         data: burialData
    //     })
    // }
    function getUrlParams(name) {
      let reg = new RegExp("(^|&)" + name + "=([^&]*)(&|$)", "i");
      let param = window.location.search.substr(1).match(reg);
      return param[2];
    }
    function isWeiXin() {
      var ua = window.navigator.userAgent.toLowerCase();
      if (ua.match(/MicroMessenger/i) == 'micromessenger') {
        return true;
      } else {
        return false;
      }
    }

    function isAndroid() {
      var ua = navigator.userAgent.toLowerCase();
      if (/android/.test(ua)) {
        return true;
      } else {
        return false;
      }
    }

    function isIos() {
      var ua = navigator.userAgent.toLowerCase();
      if (/iphone|ipad|ipod/.test(ua)) {
        return true;
      } else {
        return false;
      }
    }
    // 新增Universal Link打开函数
    function tryOpenUniversalLink(universalLink, fallbackUrl) {
      indow.location.href = fallbackUrl;
      // const iframe = document.createElement('iframe');
      // iframe.style.display = 'none';
      // iframe.src = universalLink;

      // document.body.appendChild(iframe);

      // setTimeout(() => {
      //     document.body.removeChild(iframe);
      //     window.location.href = fallbackUrl; // 如果未成功打开APP，跳转备用URL
      // }, 500);
    }
    // 新增App Links打开函数
    function tryOpenAppLink(fallbackUrl) {

      window.location.href = fallbackUrl;
      // window.location.href = appLink; // 尝试打开App Linkwindow.location.href = appLink;   
      // setTimeout(() => {
      //     // 如果仍然在当前页面，则跳转备用URL
      //     if (!document.hidden) {
      //         // window.location.href = fallbackUrl;
      //     }
      // }, 500);

      // return new Promise((resolve) => {
      //   const iframe = document.createElement('iframe');
      //   iframe.style.display = 'none';
      //   iframe.src = appLink;

      //   document.body.appendChild(iframe);

      // // 成功跳转检测
      // window.addEventListener('blur', function onBlur() {
      //     window.removeEventListener('blur', onBlur);
      //     resolve(true);
      //     document.body.removeChild(iframe);
      //     window.location.href = appLink;
      // });

      // 失败检测
      // setTimeout(() => {
      //     if (!document.hidden) {
      //         resolve(false);
      //         document.body.removeChild(iframe);
      //         window.location.href = fallbackUrl;
      //     }
      // }, 4000);
      // });
    }
    // 下载方法
    async function downLoad() {
      console.log('更新验证新的下载地址')
      //埋点区分点击下载还是自动下载
      window.collectEvent('user_behavior_event', {
        widget_id: 'click_btn_btnAppopenApp',
        widget_name: '立即打开',
        page_path: window.location.href,
        module: '公共',
        page_id: 'page_h5_download_meiju',
        page_name: '美的美居H5公共下载页',
        page_module: '',
        rank: '',
        object_type: "pgfrom",
        object_id: from,
        ext_info: {
          page_path: window.location.href
        }
      })

      console.log('opt_system----:', opt_system)
      if (isWeiXin() && opt_system == 'Harmony') {
        $mask.show()
        return
      }
      if (!isWeiXin() && opt_system == 'Harmony') {
        // window.location.href = 'appmarket://details?id=com.huawei.music'
        window.location.href = 'store://appgallery.huawei.com/app/detail?id=com.midea.meiju'
        // 直接跳转华为应用市场
        console.log('直接跳转华为应用市场')
        return
      }

      if (isWeiXin() && isAndroid()) {
        // location.href=wechatLink;
        // $mask.show()
        // window.location.href = wechatLink;
      } else {
        if (isAndroid()) {
          // 先拉起app，1.5s后调用下载链接
          setTimeout(() => {
            const iframe = document.createElement('iframe')
            iframe.style.display = 'none'
            iframe.src = 'midea-meiju://com.midea.meiju/main'
            document.body.appendChild(iframe);
          }, 100)
          setTimeout(() => {
            if (androindLink) {
              // location.href = androindLink;
              // 替换原有直接跳转代码
              tryOpenAppLink(
                androindLink // 备用下载链接
              )
            } else {
              getAndroidLink(function () {
                // location.href = androindLink;
                tryOpenAppLink(
                  // 'midea-meiju://com.midea.meiju/main', // 替换为实际App Link
                  androindLink // 备用下载链接
                )
              })
            }
          }, 1500)
        } else if (isIos()) {
          // location.href = iosLink;
          window.location.href = iosLink
          // tryOpenUniversalLink(
          //   // 'https://i.msmartlife.com/share', // 替换为实际的Universal Link
          //   iosLink // 保留原有iOS链接作为备用
          // );
        } else {
          if (androindLink) {
            location.href = androindLink;
          } else {
            getAndroidLink(function () {
              location.href = androindLink;
            })
          }
        }
      }
    }

    //关闭遮罩
    $closeBtn.click(function () {
      $mask.hide()
    });


    // 获取url参数键值对
    function getQueryStr() {
      var params = {};
      var qs = location.search.substr(1);
      var items = qs.length ? qs.split('&') : [];
      var item = null;
      var len = items.length;
      for (var i = 0; i < len; i++) {
        item = items[i].split('=');
        var key = decodeURIComponent(item[0]).toLowerCase();
        var value = decodeURIComponent(item[1]).toLowerCase();
        params[key] = value;
      }
      return params;
    }
    // 用来判断是否自动下载
    function isAutoDownload() {
      var isAuto = false;
      var queryParams = window.getQueryStr();
      if (typeof queryParams.from !== 'undefined' && queryParams.from === 'iot') {
        isAuto = true;
      }
      console.log('返回', true)
      return true;
    }
    // 点击下载
    $downloadBtn.click(function () {
      console.log('点击了立即下载')
      burialPoint('DOWNLOAD')
      downLoad();
    });

    // 点击打开小程序
    // $xcxBtn.click(function () {
    //   window.collectEvent('user_behavior_event', {
    //     widget_id:'click_open_mini_app',
    //     widget_name:'打开小程序',
    //     page_path: window.location.href,
    //     module: '公共',
    //     page_id: 'page_h5_download_meiju',
    //     page_name: '美的美居H5公共下载页',
    //     object_type:"pgfrom",
    //     object_id:from
    //   })

    // });

    // 是否自动下载
    if (isAutoDownload()) {
      // downLoad();
    }
    // setTimeout(() => {
    // downLoad();
    // },1000)

    //from = 'baidu' 显示隐私协议、权限、开发者信息
    if (pgfrom === 'bdxz') {
      $('.page-content').css({
        'padding-bottom': 'calc(1.7rem + 44px + 18px)'
      })
      $downloadHint.show()
      $author.show()
    }

  })();
})
